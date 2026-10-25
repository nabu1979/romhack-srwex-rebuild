# SPDX-License-Identifier: MIT
"""EX source-authenticated battle component assembly; no media side effects."""
import hashlib, importlib.util, sys
from pathlib import Path
from layout import CODE, DATA, fit, validate
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'analysis/battle-skip'))
import control_component as control
import input_issuer as inputs
import lifecycle_component as lifecycle

def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
capture=module('ex_capture_bundle',ROOT/'analysis/result-display/capture_component.py')
display=module('ex_display_bundle',ROOT/'analysis/result-display/native_display.py')
verifier=module('ex_hook_verifier',ROOT/'tools/verify_runtime_hooks.py')
import runtime_init

def emit(boot,target_map_effect,map_index=False,diagnostics=False):
    validate();proof=verifier.verify_blob(boot)
    # The caller must derive this exact effect bank from the hash-gated original
    # plus reviewed presentation recipes; this helper never reads a user path.
    spec=capture.reference_spec(target_map_effect)
    captured=capture.emit(**spec,diagnostics=diagnostics)
    shown=display.emit(bank_valid=captured['entries']['bank_valid'],roots_valid=captured['entries']['roots_valid'],diagnostics=diagnostics)
    state=DATA['battle_receipt'][0];receipt=DATA['display_receipt'][0]
    ib,_,il=inputs.emit(CODE['battle_input'][0],state,receipt=receipt,diagnostics=diagnostics)
    cb,_,cl=control.emit(CODE['battle_control'][0],state,receipt=receipt,prepare=shown['entries']['prepare'],diagnostics=diagnostics)
    lb,_,ll=lifecycle.emit(CODE['battle_commit'][0],receipt,shown['entries']['step'],state,index_state=DATA['index_state'][0] if map_index else None,diagnostics=diagnostics)
    init,_,init_labels=runtime_init.emit(map_index=map_index,diagnostics=diagnostics)
    parts=[('battle_input',fit('battle_input',ib),ib),('battle_control',fit('battle_control',cb),cb),('battle_commit',fit('battle_commit',lb),lb),('result_display',fit('result_display',shown['code']),shown['code']),('metadata_capture',fit('metadata_capture',captured['code']),captured['code']),('init_lifecycle',fit('init_lifecycle',init),init)]
    if diagnostics:
        import diagnostics as diag
        if map_index:raise ValueError('Metadata diagnostic code slot requires index OFF')
        diagnostic=diag.emit(metadata=True)
        parts.append(('diagnostics',fit('diagnostics',diagnostic['code']),diagnostic['code']))
        import metadata_diagnostics as md
        metadata=md.emit()
        parts.append(('metadata_diagnostics',fit('map_index',metadata['code']),metadata['code']))
    def jump(address,link=False):
        if address%4 or not 0x80200000<=address<0x80210000:raise ValueError('Resident jump target')
        return ((3 if link else 2)<<26)|((address>>2)&0x3ffffff)
    replacements={
        'calculation_table':cl['calculation'],'commit_table':ll['commit'],
        'player_input_first':jump(il['player']),'player_input_delay':0,
        'enemy_input_first':jump(il['enemy']),'enemy_input_delay':0,
        'd0_branch':jump(cl['d0_gate']),'d0_delay':0,
        'root_first':jump(ll['root']),'root_delay':0,
        'window_first':jump(shown['entries']['window_template'],True),'window_delay':0,
        'capture_81_1d_table':captured['entries']['handler'],
        'sdk_store_image_callback':captured['entries']['raw_observer'],
        'map_file_loader_first':jump(captured['entries']['file_load']),'map_file_loader_delay':0,
    }
    patches=[(address,before,replacements[role]) for role,address,before in verifier.HOOKS]
    if len(patches)!=len(replacements):raise ValueError('Every hook role accounted')
    index_proof=None
    if map_index:
        sys.path.insert(0,str(ROOT/'analysis/map-start-index'))
        index=module('ex_index_bundle',ROOT/'analysis/map-start-index/native_cache.py')
        import struct
        for pc,w in index.PREIMAGES.items():
            if struct.unpack_from('<I',boot,pc-0x8000f800)[0]!=w:raise ValueError('EX index hook preimage')
        candidate=index.emit();parts.append(('map_index',fit('map_index',candidate['code']),candidate['code']));patches.extend(candidate['patches'])
        index_proof={k:v for k,v in candidate.items() if k!='code'}
        index_proof.update(root_invalidation_composed=True,cold_initialization_composed=True)
    summary={'diagnostics':diagnostics,'map_index':index_proof,'hook_authentication':proof,'component_bytes':{n:len(b)for n,_,b in parts},'map_effect_sha256':hashlib.sha256(target_map_effect).hexdigest(),'map_effect_runtime_crc32':spec['bank_crc32'],'runtime_bank_base_from_natural_operand':True,'runtime_bank_base_state_offset':36,'runtime_exact_raw_representation_required':True,'runtime_verified':False,'remaining_runtime_limits':['original game execution pending','same-script glyph transitions across maps unverified','unknown special recipients use original animation'],'init_entry':init_labels['init'],'entries':{'input':il,'control':cl,'lifecycle':ll,'capture':captured['entries'],'display':shown['entries']}}
    return parts,patches,summary
