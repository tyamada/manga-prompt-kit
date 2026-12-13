"""Add intermediate mouth-width keyforms near release of the expression fade."""
import argparse
from pathlib import Path


def patch_builder(path):
    code = path.read_text()
    original = """float[] blend={0,.08f,.16f,.25f,1f/3,.50f,2f/3,.83f,.93f,1};
        float[] width={1,.913f,.823f,.812f,.825f,.876f,.951f,1.032f,1.037f,1};"""
    updated = """float[] blend={0,.035f,.08f,.12f,.16f,.25f,1f/3,.50f,2f/3,.83f,.93f,1};
        float[] width={1,.936f,.886f,.846f,.823f,.812f,.825f,.876f,.951f,1.032f,1.037f,1};"""
    if code.count(original) != 1:
        raise ValueError("Expected the adopted mouth-width keyforms")
    idea_width = "new float[]{.735f,.735f,.735f,.735f,.720f,.706f,.755f}):1;"
    eased_width = "new float[]{.735f,.735f,.735f,.733f,.707f,.682f,.726f}):1;"
    if code.count(idea_width) != 1:
        raise ValueError("Expected the adopted idea width keyforms")
    path.write_text(code.replace(original, updated).replace(idea_width, eased_width))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("builder", type=Path)
    patch_builder(parser.parse_args().builder)
