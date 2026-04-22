import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class RuntimeTracer:
    """
    Experimental tracer that monkey-patches LangChain to observe prompt flows.
    """
    
    def __init__(self):
        self.observed_edges: List[Dict[str, Any]] = []
        self._original_call = None

    def start(self):
        """
        Starts tracing by patching LangChain LLMChain.
        """
        try:
            from langchain.chains import LLMChain
            self._original_call = LLMChain.__call__
            
            # Use a closure to capture 'self'
            tracer_self = self
            
            def patched_call(chain_instance, inputs, *args, **kwargs):
                # Capture the prompt text and name
                prompt_text = ""
                if hasattr(chain_instance, "prompt"):
                    prompt_text = str(chain_instance.prompt)
                
                # Execute original call
                result = tracer_self._original_call(chain_instance, inputs, *args, **kwargs)
                
                # Log the observation
                tracer_self.observed_edges.append({
                    "timestamp": datetime.now().isoformat(),
                    "prompt_name": getattr(chain_instance, "prompt_name", "unknown"),
                    "prompt_text": prompt_text,
                    "inputs": inputs,
                    "output": result
                })
                return result
            
            LLMChain.__call__ = patched_call
            logger.info("LangChain tracing started.")
        except ImportError:
            logger.warning("LangChain not installed, tracing unavailable.")
        except Exception as e:
            logger.error(f"Failed to start tracing: {e}")

    def stop(self, output_path: str):
        """
        Stops tracing and saves results.
        """
        try:
            from langchain.chains import LLMChain
            if self._original_call:
                LLMChain.__call__ = self._original_call
            
            with open(output_path, "w") as f:
                json.dump(self.observed_edges, f, indent=2)
            logger.info(f"Tracing stopped. Saved {len(self.observed_edges)} edges to {output_path}")
        except Exception as e:
            logger.error(f"Failed to stop tracing: {e}")

def start_tracing():
    global _global_tracer
    _global_tracer = RuntimeTracer()
    _global_tracer.start()

def stop_tracing(path: str = "traced_edges.json"):
    global _global_tracer
    if _global_tracer:
        _global_tracer.stop(path)
