"""Front ends for people: Jupyter/Colab gallery, desktop matplotlib gallery, and their shared controller."""

from .controller import GalleryController
from .mpl import MatplotlibGallery, edit_handles_dialog

__all__ = ["GalleryController", "MatplotlibGallery", "edit_handles_dialog", "JupyterGallery"]


def __getattr__(name):
    if name == "JupyterGallery":
        from .jupyter import JupyterGallery
        return JupyterGallery
    raise AttributeError(name)
