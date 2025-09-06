1. Use LangChain, Agents, tools to build agentic system
2. Build following agents
   1. Agent to read and clone the repo
      1. Accept the repo url and git token to clone the repo
      2. Clone the repo in temp folder
      3. Once it's done, pass the location of the cloned repo to agent which can vectorise the repo.
   2. Agent to vectorise the repo with extracting the content of the code files.
      1. Add context embedding for each of the code file and add metadata
      2. Use code task based vectorisation
      3. Use ChromaDB for vector store and metadata store.
   3. Agent to search the vector data for user query
      1. leverate the context search on context embedding for accurate search
      2. When searching, try to get repo name, file name or any other variable name to search first in metadata to find the files to include.
      3. Rank files based on best match and allow to pull top x, where x can be configurable.
   4. Agent to find meaning of the user query and confirm the intent. Use RaAct base approach to get confidence score to pass the query to Agent to search the vector data to pull the right data. Once the intent is found send the intent in json format to Orchastrator Agent.
   5. Orchastrator agent is master agent - which leverage clone repo agent, vectorize agent, search agent and meaning find agent. Use these agent as required. 
   