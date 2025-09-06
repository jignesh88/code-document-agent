"""Task Orchestrator for coordinating complex multi-step operations."""

import asyncio
from typing import Dict, List, Optional, Any, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid
import structlog
from tenacity import retry, stop_after_attempt, wait_exponential

logger = structlog.get_logger(__name__)


class TaskStatus(Enum):
    """Task execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class TaskPriority(Enum):
    """Task priority levels."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


@dataclass
class Task:
    """Represents a single task in the orchestration system."""
    id: str
    name: str
    handler: Callable
    args: List[Any] = field(default_factory=list)
    kwargs: Dict[str, Any] = field(default_factory=dict)
    dependencies: List[str] = field(default_factory=list)
    priority: TaskPriority = TaskPriority.NORMAL
    timeout_seconds: int = 300
    max_retries: int = 3
    status: TaskStatus = TaskStatus.PENDING
    result: Optional[Any] = None
    error: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    """Represents an execution plan for a set of tasks."""
    id: str
    name: str
    tasks: Dict[str, Task] = field(default_factory=dict)
    execution_order: List[List[str]] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


class TaskOrchestrator:
    """Coordinates complex multi-step operations with dependency management."""
    
    def __init__(self, max_concurrent_tasks: int = 5):
        """Initialize the task orchestrator."""
        self.max_concurrent_tasks = max_concurrent_tasks
        self.execution_plans: Dict[str, ExecutionPlan] = {}
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.semaphore = asyncio.Semaphore(max_concurrent_tasks)
        
        logger.info(
            "TaskOrchestrator initialized",
            max_concurrent_tasks=max_concurrent_tasks
        )
    
    def create_execution_plan(self, name: str) -> str:
        """Create a new execution plan."""
        plan_id = str(uuid.uuid4())
        plan = ExecutionPlan(id=plan_id, name=name)
        self.execution_plans[plan_id] = plan
        
        logger.info(
            "Created execution plan",
            plan_id=plan_id,
            name=name
        )
        
        return plan_id
    
    def add_task(
        self,
        plan_id: str,
        name: str,
        handler: Callable,
        args: List[Any] = None,
        kwargs: Dict[str, Any] = None,
        dependencies: List[str] = None,
        priority: TaskPriority = TaskPriority.NORMAL,
        timeout_seconds: int = 300,
        max_retries: int = 3,
        metadata: Dict[str, Any] = None
    ) -> str:
        """Add a task to an execution plan."""
        plan = self.execution_plans.get(plan_id)
        if not plan:
            raise ValueError(f"Execution plan {plan_id} not found")
        
        task_id = str(uuid.uuid4())
        task = Task(
            id=task_id,
            name=name,
            handler=handler,
            args=args or [],
            kwargs=kwargs or {},
            dependencies=dependencies or [],
            priority=priority,
            timeout_seconds=timeout_seconds,
            max_retries=max_retries,
            metadata=metadata or {}
        )
        
        plan.tasks[task_id] = task
        
        logger.info(
            "Added task to execution plan",
            plan_id=plan_id,
            task_id=task_id,
            name=name,
            dependencies=dependencies or []
        )
        
        return task_id
    
    def _calculate_execution_order(self, plan: ExecutionPlan) -> List[List[str]]:
        """Calculate the execution order based on dependencies."""
        tasks = plan.tasks
        execution_order = []
        remaining_tasks = set(tasks.keys())
        
        while remaining_tasks:
            # Find tasks with no unmet dependencies
            ready_tasks = []
            for task_id in remaining_tasks:
                task = tasks[task_id]
                unmet_deps = [dep for dep in task.dependencies if dep in remaining_tasks]
                if not unmet_deps:
                    ready_tasks.append(task_id)
            
            if not ready_tasks:
                # Circular dependency or other issue
                raise ValueError(
                    f"Cannot resolve dependencies for remaining tasks: {remaining_tasks}"
                )
            
            # Sort by priority
            ready_tasks.sort(
                key=lambda tid: tasks[tid].priority.value, 
                reverse=True
            )
            
            execution_order.append(ready_tasks)
            remaining_tasks -= set(ready_tasks)
        
        return execution_order
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10)
    )
    async def _execute_task(self, task: Task) -> Any:
        """Execute a single task with retry logic."""
        async with self.semaphore:
            try:
                task.status = TaskStatus.RUNNING
                task.started_at = datetime.utcnow()
                
                logger.info(
                    "Starting task execution",
                    task_id=task.id,
                    name=task.name
                )
                
                # Execute the task with timeout
                result = await asyncio.wait_for(
                    self._run_handler(task),
                    timeout=task.timeout_seconds
                )
                
                task.result = result
                task.status = TaskStatus.COMPLETED
                task.completed_at = datetime.utcnow()
                
                logger.info(
                    "Task completed successfully",
                    task_id=task.id,
                    name=task.name,
                    duration=(task.completed_at - task.started_at).total_seconds()
                )
                
                return result
                
            except asyncio.TimeoutError:
                error_msg = f"Task {task.name} timed out after {task.timeout_seconds} seconds"
                task.error = error_msg
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.utcnow()
                
                logger.error(
                    "Task timed out",
                    task_id=task.id,
                    name=task.name,
                    timeout=task.timeout_seconds
                )
                
                raise
                
            except Exception as e:
                error_msg = f"Task {task.name} failed: {str(e)}"
                task.error = error_msg
                task.status = TaskStatus.FAILED
                task.completed_at = datetime.utcnow()
                
                logger.error(
                    "Task failed",
                    task_id=task.id,
                    name=task.name,
                    error=str(e)
                )
                
                raise
    
    async def _run_handler(self, task: Task) -> Any:
        """Run the task handler, handling both sync and async functions."""
        handler = task.handler
        args = task.args
        kwargs = task.kwargs
        
        if asyncio.iscoroutinefunction(handler):
            return await handler(*args, **kwargs)
        else:
            # Run synchronous function in thread pool
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, lambda: handler(*args, **kwargs))
    
    async def execute_plan(
        self, 
        plan_id: str,
        fail_fast: bool = True
    ) -> Dict[str, Any]:
        """Execute an execution plan."""
        plan = self.execution_plans.get(plan_id)
        if not plan:
            raise ValueError(f"Execution plan {plan_id} not found")
        
        try:
            plan.status = TaskStatus.RUNNING
            plan.started_at = datetime.utcnow()
            
            logger.info(
                "Starting execution plan",
                plan_id=plan_id,
                name=plan.name,
                task_count=len(plan.tasks)
            )
            
            # Calculate execution order
            plan.execution_order = self._calculate_execution_order(plan)
            
            results = {}
            failed_tasks = []
            
            # Execute tasks in order
            for batch in plan.execution_order:
                batch_tasks = [plan.tasks[task_id] for task_id in batch]
                
                # Execute batch in parallel
                batch_coroutines = [
                    self._execute_task(task) for task in batch_tasks
                ]
                
                try:
                    batch_results = await asyncio.gather(*batch_coroutines)
                    
                    # Store results
                    for task, result in zip(batch_tasks, batch_results):
                        results[task.id] = result
                        
                except Exception as e:
                    # Handle batch failure
                    for task in batch_tasks:
                        if task.status == TaskStatus.FAILED:
                            failed_tasks.append(task.id)
                    
                    if fail_fast:
                        logger.error(
                            "Execution plan failed (fail-fast mode)",
                            plan_id=plan_id,
                            failed_tasks=failed_tasks,
                            error=str(e)
                        )
                        plan.status = TaskStatus.FAILED
                        plan.completed_at = datetime.utcnow()
                        raise
                    else:
                        logger.warning(
                            "Some tasks failed, continuing execution",
                            plan_id=plan_id,
                            failed_tasks=failed_tasks
                        )
            
            # Determine final status
            if failed_tasks:
                plan.status = TaskStatus.FAILED
            else:
                plan.status = TaskStatus.COMPLETED
            
            plan.completed_at = datetime.utcnow()
            
            execution_summary = {
                "plan_id": plan_id,
                "status": plan.status.value,
                "total_tasks": len(plan.tasks),
                "completed_tasks": len([t for t in plan.tasks.values() if t.status == TaskStatus.COMPLETED]),
                "failed_tasks": len(failed_tasks),
                "duration": (plan.completed_at - plan.started_at).total_seconds(),
                "results": results
            }
            
            logger.info(
                "Execution plan completed",
                **execution_summary
            )
            
            return execution_summary
            
        except Exception as e:
            plan.status = TaskStatus.FAILED
            plan.completed_at = datetime.utcnow()
            
            logger.error(
                "Execution plan failed",
                plan_id=plan_id,
                error=str(e)
            )
            
            raise
    
    def get_plan_status(self, plan_id: str) -> Optional[Dict[str, Any]]:
        """Get the status of an execution plan."""
        plan = self.execution_plans.get(plan_id)
        if not plan:
            return None
        
        task_statuses = {}
        for task_id, task in plan.tasks.items():
            task_statuses[task_id] = {
                "name": task.name,
                "status": task.status.value,
                "created_at": task.created_at.isoformat(),
                "started_at": task.started_at.isoformat() if task.started_at else None,
                "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                "error": task.error
            }
        
        return {
            "plan_id": plan_id,
            "name": plan.name,
            "status": plan.status.value,
            "created_at": plan.created_at.isoformat(),
            "started_at": plan.started_at.isoformat() if plan.started_at else None,
            "completed_at": plan.completed_at.isoformat() if plan.completed_at else None,
            "tasks": task_statuses
        }
    
    def cancel_plan(self, plan_id: str):
        """Cancel an execution plan."""
        plan = self.execution_plans.get(plan_id)
        if not plan:
            return
        
        plan.status = TaskStatus.CANCELLED
        plan.completed_at = datetime.utcnow()
        
        # Cancel running tasks
        for task_id, task in plan.tasks.items():
            if task.status == TaskStatus.RUNNING:
                task.status = TaskStatus.CANCELLED
                task.completed_at = datetime.utcnow()
        
        logger.info("Cancelled execution plan", plan_id=plan_id)
    
    def cleanup_completed_plans(self, max_age_hours: int = 24):
        """Clean up completed execution plans older than max_age_hours."""
        cutoff_time = datetime.utcnow().timestamp() - (max_age_hours * 3600)
        
        plans_to_remove = []
        for plan_id, plan in self.execution_plans.items():
            if (plan.status in [TaskStatus.COMPLETED, TaskStatus.FAILED, TaskStatus.CANCELLED] and
                plan.completed_at and 
                plan.completed_at.timestamp() < cutoff_time):
                plans_to_remove.append(plan_id)
        
        for plan_id in plans_to_remove:
            del self.execution_plans[plan_id]
        
        logger.info(
            "Cleaned up completed plans",
            removed_count=len(plans_to_remove),
            max_age_hours=max_age_hours
        )