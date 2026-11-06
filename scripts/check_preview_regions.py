"""Pure release guard: honor committed regions per Preview, never project settings."""
import re

def deployment_region_options(config):
    regions=config.get('regions')
    if (not isinstance(regions,list) or not regions
            or any(not isinstance(r,str) or not re.fullmatch(r'[a-z]{3}\d',r) for r in regions)
            or len(set(regions))!=len(regions)):
        raise ValueError('Missing or invalid committed Preview regions')
    return {'regions':list(regions)}

def verify_preview_regions(config,deployment):
    expected=deployment_region_options(config)['regions']
    if deployment.get('target') is not None or deployment.get('regions')!=expected:
        raise ValueError('Preview deployment does not match committed regions')
    return expected
