import logging

from app.config import Settings
from app.services.generation.base import BriefContext, TextGenerator
from app.services.generation.llm import LLMGenerator
from app.services.generation.template import TemplateGenerator

logger = logging.getLogger(__name__)


def get_generator(settings: Settings) -> TextGenerator:
    """Pick one implementation. Missing keys always resolve to templates."""
    provider = (settings.text_provider or "auto").strip().lower()
    has_key = bool(settings.llm_api_key and settings.llm_api_key.strip())
    if provider == "template" or (provider == "auto" and not has_key) or (provider == "llm" and not has_key):
        return TemplateGenerator()
    if provider in {"auto", "llm"} and has_key:
        return LLMGenerator(settings.llm_api_key.strip(), settings.llm_model, settings.llm_base_url)
    return TemplateGenerator()


def generate_ad(generator: TextGenerator, brief: BriefContext, channel: str, variation: int) -> dict:
    return _with_template_fallback(generator, "generate_ad", brief, channel, variation)


def generate_landing_page(generator: TextGenerator, brief: BriefContext, variation: int) -> dict:
    return _with_template_fallback(generator, "generate_landing_page", brief, variation)


def generate_registration_form(generator: TextGenerator, brief: BriefContext, variation: int) -> dict:
    return _with_template_fallback(generator, "generate_registration_form", brief, variation)


def _with_template_fallback(generator: TextGenerator, method: str, *args):
    try:
        result = getattr(generator, method)(*args)
        if not isinstance(result, dict):
            raise ValueError("Generator returned a non-object")
        return result
    except Exception:
        if generator.name == "template":
            raise
        logger.warning("LLM generation failed for %s; using the template generator", method)
        template = TemplateGenerator()
        return getattr(template, method)(*args)
