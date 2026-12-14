"""Intentionally not wired into core. No provider, network or model call."""
class LLMDisabled(RuntimeError): pass

def synthesize(*args,**kwargs):
    raise LLMDisabled("Private synthesis is not implemented or enabled in this starter")
