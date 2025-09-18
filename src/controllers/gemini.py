from utils.config import Config
import asyncio
import os
import logging

logger = logging.getLogger(__name__)

class GeminiController:

    def __init__(self):
        self.timeout = int(getattr(Config, 'GEMINI_TIMEOUT', 30))
        self.max_retries = int(getattr(Config, 'GEMINI_MAX_RETRIES', 3))

    async def is_available(self) -> bool:

        try:

            result = await asyncio.create_subprocess_exec(
                "gemini", "--version",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(result.communicate(), timeout=10)
            if result.returncode == 0:
                print("Gemini CLI is available.")
                print(stdout_bytes.decode().strip())
                return True
            else:
                print("Gemini CLI is not available.")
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
            # Use Gemini CLI to generate content
            cmd = ["gemini", "--prompt", query, "--model", model]
            if sandbox:
                cmd.append("-s")
            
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


    # Switches to the directory specified and analyses either the file provided or the whole directory
    async def analyze(self, prompt: str, working_dir: str, model: str = "gemini-2.5-flash", sandbox: bool = False) -> str:
        """
        Run Gemini CLI from a specific working directory for file/directory analysis
        """
        
        try:
            # Build command
            cmd = ["gemini", "--prompt", prompt, "--model", model]
            if sandbox:
                cmd.append("-s")
            
            # Run from the specified directory
            result = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=working_dir
            )

            stdout_bytes, stderr_bytes = await asyncio.wait_for(result.communicate(), timeout=self.timeout)
            if result.returncode == 0:
                return stdout_bytes.decode().strip()
            else:
                error_msg = stderr_bytes.decode().strip()
                logger.error(f"Gemini error in {working_dir}: {error_msg}")
                return f"Error communicating with Gemini: {error_msg}"

        except asyncio.TimeoutError:
            logger.error(f"Timeout while communicating with Gemini in {working_dir}.")
            return "Timeout while communicating with Gemini."
        except Exception as e:
            logger.error(f"Error communicating with Gemini in {working_dir}: {e}")
            return f"Error communicating with Gemini: {str(e)}"

