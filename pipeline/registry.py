from .scene import SceneStage
from .lens import LensStage
from .olpf import OlpfStage
from .cfa import CfaStage
from .sensor import SensorStage
from .gain import GainStage
from .adc import AdcStage
from .demosaic import DemosaicStage
from .white_balance import WhiteBalanceStage
from .ccm import CcmStage
from .gamma import GammaStage


def build_pipeline():
    return [
        SceneStage(),
        LensStage(),
        OlpfStage(),
        CfaStage(),
        SensorStage(),
        GainStage(),
        AdcStage(),
        DemosaicStage(),
        WhiteBalanceStage(),
        CcmStage(),
        GammaStage(),
    ]


def run_pipeline(stages, params, ctx):
    results = []
    for stage in stages:
        diag = stage.process(ctx, params.get(stage.name, {}))
        results.append((stage, diag))
    return results
