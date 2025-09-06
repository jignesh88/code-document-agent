using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Authentication.JwtBearer;
using System.Security.Claims;
using CodeAgent.Services;
using CodeAgent.Models;
namespace CodeAgent.Controllers
{
  [ApiController]
  [Route("api/[controller]")]
  [Authorize(AuthenticationSchemes = JwtBearerDefaults.AuthenticationScheme)]
  public class UserController : ControllerBase
  {
    private readonly IUserService _userService;
    private readonly IImageService _imageService;
    private readonly ILogger<UserController> _logger;

    public UserController(IUserService userService, IImageService imageService, ILogger<UserController> logger)
    {
      _userService = userService;
      _imageService = imageService;
      _logger = logger;
    }

    [HttpGet("profile")]
    public async Task<IActionResult> GetProfile()
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      var profile = await _userService.GetUserProfileAsync(userId);
      if (profile == null)
        return NotFound();

      return Ok(profile);
    }

    [HttpPut("profile")]
    public async Task<IActionResult> UpdateProfile([FromBody] UpdateProfileRequest request)
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      var result = await _userService.UpdateUserProfileAsync(userId, request);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(result.Data);
    }

    [HttpPost("profile/image")]
    public async Task<IActionResult> UploadProfileImage(IFormFile image)
    {
      if (image == null || image.Length == 0)
        return BadRequest("No image file provided");

      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      if (!IsValidImage(image))
        return BadRequest("Invalid image format. Only JPG, PNG, and GIF are allowed.");

      if (image.Length > 5 * 1024 * 1024) // 5MB limit
        return BadRequest("Image size must be less than 5MB");

      var result = await _imageService.UploadProfileImageAsync(userId, image);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new { ImageUrl = result.Data });
    }

    [HttpDelete("profile/image")]
    public async Task<IActionResult> DeleteProfileImage()
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      var result = await _imageService.DeleteProfileImageAsync(userId);
      if (!result.Success)
        return BadRequest(result.Message);

      return NoContent();
    }

    [HttpPost("oauth/google")]
    [AllowAnonymous]
    public async Task<IActionResult> GoogleOAuth([FromBody] GoogleOAuthRequest request)
    {
      var result = await _userService.AuthenticateGoogleUserAsync(request.IdToken);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new
      {
        AccessToken = result.Data.AccessToken,
        RefreshToken = result.Data.RefreshToken,
        ExpiresIn = result.Data.ExpiresIn
      });
    }

    [HttpPost("oauth/facebook")]
    [AllowAnonymous]
    public async Task<IActionResult> FacebookOAuth([FromBody] FacebookOAuthRequest request)
    {
      var result = await _userService.AuthenticateFacebookUserAsync(request.AccessToken);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new
      {
        AccessToken = result.Data.AccessToken,
        RefreshToken = result.Data.RefreshToken,
        ExpiresIn = result.Data.ExpiresIn
      });
    }

    [HttpPost("refresh-token")]
    [AllowAnonymous]
    public async Task<IActionResult> RefreshToken([FromBody] RefreshTokenRequest request)
    {
      var result = await _userService.RefreshTokenAsync(request.RefreshToken);
      if (!result.Success)
        return BadRequest(result.Message);

      return Ok(new
      {
        AccessToken = result.Data.AccessToken,
        RefreshToken = result.Data.RefreshToken,
        ExpiresIn = result.Data.ExpiresIn
      });
    }

    [HttpPost("logout")]
    public async Task<IActionResult> Logout()
    {
      var userId = User.FindFirst(ClaimTypes.NameIdentifier)?.Value;
      if (string.IsNullOrEmpty(userId))
        return Unauthorized();

      await _userService.LogoutUserAsync(userId);
      return NoContent();
    }

    [HttpGet("users")]
    [Authorize(Roles = "Admin")]
    public async Task<IActionResult> GetUsers([FromQuery] int page = 1, [FromQuery] int pageSize = 10)
    {
      var result = await _userService.GetUsersAsync(page, pageSize);
      return Ok(result);
    }

    private static bool IsValidImage(IFormFile file)
    {
      var allowedExtensions = new[] { ".jpg", ".jpeg", ".png", ".gif" };
      var extension = Path.GetExtension(file.FileName).ToLowerInvariant();
      return allowedExtensions.Contains(extension);
    }
  }

  public class UpdateProfileRequest
  {
    public string? FirstName { get; set; }
    public string? LastName { get; set; }
    public string? Email { get; set; }
    public string? PhoneNumber { get; set; }
    public DateTime? DateOfBirth { get; set; }
  }

  public class GoogleOAuthRequest
  {
    public required string IdToken { get; set; }
  }

  public class FacebookOAuthRequest
  {
    public required string AccessToken { get; set; }
  }

  public class RefreshTokenRequest
  {
    public required string RefreshToken { get; set; }
  }
}