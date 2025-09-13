from utils.config import Config
import asyncio
import logging

logger = logging.getLogger(__name__)

class GeminiController:

    def __init__(self):
        self.timeout = Config.GEMINI_TIMEOUT
        self.max_retries = Config.GEMINI_MAX_RETRIES

    async def is_available(self) -> bool:

        try:

            result = await asyncio.create_subprocess_exec(
                "gcloud", "ai", "models", "list", "--filter=displayName:gemini*", "--limit=1",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(result.communicate(), timeout=10)
            if result.returncode == 0:
                print("Gemini is available via gcloud ai.")
                print(stdout_bytes.decode().strip())
                return True
            else:
                print("Gemini is not available via gcloud ai.")
                print(stderr_bytes.decode().strip())
                return False

        except asyncio.TimeoutError:
            logger.error("Timeout while checking Gemini availability.")
            return False
        except FileNotFoundError as e:
            logger.error("Gemini command not found. Please ensure Gemini is installed and in your path.")
            return False
        except Exception as e:
            logger.error(f"Error checking Gemini availability: {e}")
            return False
        
    async def ask_gemini(self, query: str, model: str = "gemini-2.5-flash", sandbox: bool = False) -> str:

        try:
            # Use gcloud ai to generate content with Gemini
            cmd = ["gcloud", "ai", "generate-text", "--model", model, "--prompt", query]
            
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(result.communicate(), timeout=self.timeout)
            if result.returncode == 0:
                return stdout_bytes.decode().strip()
            else:
                error_msg = stderr_bytes.decode().strip()
                logger.error(f"Gemini error: {error_msg}")
                return f"Error communicating with Gemini: {error_msg}"

        except asyncio.TimeoutError:
            logger.error("Timeout while communicating with Gemini.")
            return "Timeout while communicating with Gemini."
        except Exception as e:
            logger.error(f"Error communicating with Gemini: {e}")
            return f"Error communicating with Gemini: {str(e)}"
