"""The patched Warp stack must only resolve on Apple Silicon."""

import tomllib
from pathlib import Path

import pytest
from packaging.markers import Marker


@pytest.mark.parametrize(
    "system,machine,metal",
    [
        ("darwin", "arm64", True),
        ("darwin", "x86_64", False),
        ("linux", "aarch64", False),
        ("linux", "x86_64", False),
    ],
)
def test_metal_stack_is_platform_specific(system, machine, metal):
    lock = tomllib.loads((Path(__file__).parents[1] / "uv.lock").read_text())
    root = next(p for p in lock["package"] if p["name"] == "mjlab-microduck")
    platform = {"sys_platform": system, "platform_machine": machine}
    deps = [
        dep for dep in root["dependencies"]
        if "marker" not in dep or Marker(dep["marker"]).evaluate(platform)
    ]

    def selected(name):
        return [dep for dep in deps if dep["name"] == name]

    assert len(selected("warp-metal")) == int(metal)
    assert len(selected("mujoco-warp")) == int(metal)
    (mjlab,) = selected("mjlab")
    (warp,) = selected("warp-lang")
    assert ("url" in mjlab["source"]) == metal
    if metal:
        # The overlay targets exactly one warp-lang release.
        overlay = next(p for p in lock["package"] if p["name"] == "warp-metal")
        assert overlay["version"].rsplit(".", 1)[0] == warp["version"]
