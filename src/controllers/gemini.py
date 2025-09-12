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
                "gemini", "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(result.communicate(), timeout=10)
            print(dir(result))
            if result.returncode == 0:
                print("Gemini is available.")
                print(stdout_bytes.decode().strip())
            else:
                print("Gemini is not available.")
                print(stderr_bytes.decode().strip())

        except asyncio.TimeoutError:
            logger.error("Timeout while checking Gemini availability.")
            return False
        except FileNotFoundError as e:
            logger.error("Gemini command not found. Please ensure Gemini is installed and in your path.")
            return False
        except Exception as e:
            logger.error(f"Error checking Gemini availability: {e}")
            return False
            
