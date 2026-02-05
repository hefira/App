from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Literal


Scenario = Literal["gaming", "video_editing", "coding"]
FormFactor = Literal["desktop", "gaming_laptop", "thin_light"]
DeviceType = Literal["mac", "pc"]


@dataclass(frozen=True)
class CPU:
    name: str
    single_core_score: float
    multi_core_score: float


@dataclass(frozen=True)
class GPU:
    name: str
    tflops: float
    vram_gb: float
    architecture_factor: float | None = None


@dataclass(frozen=True)
class SystemProfile:
    device_type: DeviceType
    form_factor: FormFactor
    cpu: CPU
    gpu: GPU
    memory_bandwidth_gbps: float
    unified_memory: bool = False
    translation_layer: bool = False


@dataclass(frozen=True)
class PerformanceResult:
    fps_1080p: float
    fps_1440p: float
    fps_4k: float
    render_minutes_4k_10min: float
    coding_score: float
    radar_metrics: Dict[str, float]


RESOLUTION_SCALING = {
    "1080p": 1.0,
    "1440p": 0.7,
    "4k": 0.45,
}

THERMAL_THROTTLING = {
    "desktop": 1.0,
    "gaming_laptop": 0.9,
    "thin_light": 0.85,
}


def _architecture_factor(system: SystemProfile) -> float:
    if system.gpu.architecture_factor is not None:
        return system.gpu.architecture_factor
    if system.device_type == "mac":
        return 0.7 if system.translation_layer else 0.85
    return 1.0


def _cpu_index(cpu: CPU) -> float:
    return cpu.single_core_score * 0.4 + cpu.multi_core_score * 0.6


def _gpu_index(gpu: GPU) -> float:
    return gpu.tflops * 100.0


def _bottleneck_penalty(cpu_index: float, gpu_index: float) -> float:
    if gpu_index <= 0:
        return 1.0
    ratio = cpu_index / gpu_index
    if ratio >= 0.9:
        return 1.0
    if ratio <= 0.5:
        return 0.75
    return 0.75 + (ratio - 0.5) * (0.25 / 0.4)


def _estimate_fps(system: SystemProfile) -> Dict[str, float]:
    architecture_factor = _architecture_factor(system)
    throttling = THERMAL_THROTTLING[system.form_factor]
    cpu_index = _cpu_index(system.cpu)
    gpu_index = _gpu_index(system.gpu)
    penalty = _bottleneck_penalty(cpu_index, gpu_index)

    fps_base = system.gpu.tflops * architecture_factor
    return {
        "1080p": fps_base * RESOLUTION_SCALING["1080p"] * penalty * throttling,
        "1440p": fps_base * RESOLUTION_SCALING["1440p"] * penalty * throttling,
        "4k": fps_base * RESOLUTION_SCALING["4k"] * penalty * throttling,
    }


def _estimate_render_time(system: SystemProfile) -> float:
    baseline_minutes = 30.0
    cpu_factor = max(system.cpu.multi_core_score, 1.0) / 10000.0
    bandwidth_factor = max(system.memory_bandwidth_gbps, 1.0) / 200.0
    unified_bonus = 1.1 if system.unified_memory else 1.0
    throttling = THERMAL_THROTTLING[system.form_factor]

    speed_index = cpu_factor * 0.65 + bandwidth_factor * 0.35
    speed_index *= unified_bonus * throttling
    return baseline_minutes / max(speed_index, 0.2)


def _estimate_coding_score(system: SystemProfile) -> float:
    single = system.cpu.single_core_score
    efficiency = 1.1 if system.device_type == "mac" else 1.0
    throttling = THERMAL_THROTTLING[system.form_factor]
    return single * efficiency * throttling


def _normalize(value: float, min_value: float, max_value: float) -> float:
    if max_value == min_value:
        return 0.0
    return max(0.0, min(100.0, (value - min_value) / (max_value - min_value) * 100.0))


def calculatePerformance(system: SystemProfile, scenario: Scenario) -> PerformanceResult:
    fps = _estimate_fps(system)
    render_time = _estimate_render_time(system)
    coding_score = _estimate_coding_score(system)

    radar_metrics = {
        "single_core_speed": _normalize(system.cpu.single_core_score, 800, 2500),
        "multi_core_speed": _normalize(system.cpu.multi_core_score, 4000, 30000),
        "gpu_power": _normalize(system.gpu.tflops, 2, 120),
        "memory_latency": _normalize(1 / max(system.memory_bandwidth_gbps, 1.0), 1 / 1200, 1 / 50),
        "power_efficiency": _normalize(
            (1.2 if system.device_type == "mac" else 1.0) * THERMAL_THROTTLING[system.form_factor],
            0.7,
            1.2,
        ),
    }

    return PerformanceResult(
        fps_1080p=fps["1080p"],
        fps_1440p=fps["1440p"],
        fps_4k=fps["4k"],
        render_minutes_4k_10min=render_time,
        coding_score=coding_score,
        radar_metrics=radar_metrics,
    )
