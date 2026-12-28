"""Monta o projeto GameMaker a partir dos desenhos do jogo.

Corta `referencia/sprites.png` em sprites do GameMaker (um por desenho, com os seus quadros), regista
os objetos, scripts e salas que existirem nas pastas e reescreve a lista de recursos do projeto.
Pode correr-se as vezes que for preciso: os identificadores saem sempre iguais.

    python tools/gamemaker.py
"""
import json
import re
import shutil
import uuid
from pathlib import Path

from PIL import Image

import fundo
import menu

ROOT = Path(__file__).resolve().parent.parent
SPACE = uuid.UUID('6f1d2b0e-5c0a-4d43-9a57-2f9f0c1d7a11')
IDE = '2024.14.4.222'

# Desenhos do jogo web que a versão GameMaker não usa
SKIP = {'button_buy', 'button_buy_text', 'board_record', 'text_start', 'board_points', 'board_coins', 'board_store_coins', 'end_panel',
        'pause_panel', 'price_tag', 'dots', 'wallpaper01', 'wallpaper02', 'wallpaper03', 'sky_dusk', 'sky_night', 'sky_dawn', 'button_next', 'button_previous'}

# Onde fica o centro do corpo de cada pato, que é por onde ele roda
def origin(name, w):
    if not name.startswith('duck'):
        return 0, 0
    return {42: (21, 27), 32: (16, 15)}.get(w, (15, 15))

# O número da versão, que aparece no menu do jogo e vai no pacote Android. Sobe 1 em versao.txt a cada publicação.
VERSION = int((ROOT / 'versao.txt').read_text().strip())


def folder(name):
    if name.startswith(('duck', 'swim_')):
        return 'patos'
    if name.startswith('button_'):
        return 'botoes'
    if name.startswith(('fundo_', 'trunk_', 'transition', 'lake', 'reeds', 'lily')):
        return 'cenario'
    if name.startswith(('frame', 'goal_', 'numbers', 'label_', 'name_', 'text_', 'end_', 'pause_', 'price_', 'count', 'dots', 'logo', 'medal')):
        return 'tabuletas'
    return 'jogo'


def uid(*parts):
    return str(uuid.uuid5(SPACE, '/'.join(map(str, parts))))


def dump(data):
    """JSON à maneira do GameMaker: com vírgula também depois do último elemento."""
    text = json.dumps(data, indent=2, ensure_ascii=False)
    return re.sub(r'(?<=[^\[{\s,])\n(\s*[}\]])', r',\n\1', text) + '\n'


def load(path):
    return json.loads(re.sub(r',(\s*[}\]])', r'\1', path.read_text(encoding='utf-8-sig')))


def ref(kind, name):
    return {'name': name, 'path': f'{kind}/{name}/{name}.yy'}


def parent(name, path=None):
    return {'name': name, 'path': f'folders/{path or name}.yy'}


def sprite(name, frames, group):
    spr = 'spr_' + name
    w, h = frames[0].size
    ox, oy = origin(name, w)
    out = ROOT / 'sprites' / spr
    layer = uid(spr, 'layer')
    ids = [uid(spr, i) for i in range(len(frames))]
    for frame, image in zip(ids, frames):
        (out / 'layers' / frame).mkdir(parents=True, exist_ok=True)
        image.save(out / f'{frame}.png')
        image.save(out / 'layers' / frame / f'{layer}.png')
    keys = [{
        '$Keyframe<SpriteFrameKeyframe>': '',
        'Channels': {'0': {'$SpriteFrameKeyframe': '', 'Id': {'name': frame, 'path': f'sprites/{spr}/{spr}.yy'},
                           'resourceType': 'SpriteFrameKeyframe', 'resourceVersion': '2.0'}},
        'Disabled': False, 'id': uid(spr, 'key', i), 'IsCreationKey': False, 'Key': float(i), 'Length': 1.0,
        'resourceType': 'Keyframe<SpriteFrameKeyframe>', 'resourceVersion': '2.0', 'Stretch': False,
    } for i, frame in enumerate(ids)]
    store = lambda kind: {f'$KeyframeStore<{kind}>': '', 'Keyframes': [], 'resourceType': f'KeyframeStore<{kind}>', 'resourceVersion': '2.0'}
    (out / f'{spr}.yy').write_text(dump({
        '$GMSprite': 'v2', '%Name': spr, 'bboxMode': 0, 'bbox_bottom': h - 1, 'bbox_left': 0, 'bbox_right': w - 1, 'bbox_top': 0,
        'collisionKind': 1, 'collisionTolerance': 0, 'DynamicTexturePage': False, 'edgeFiltering': False, 'For3D': False,
        'frames': [{'$GMSpriteFrame': 'v1', '%Name': f, 'name': f, 'resourceType': 'GMSpriteFrame', 'resourceVersion': '2.0'} for f in ids],
        'gridX': 0, 'gridY': 0, 'height': h, 'HTile': False,
        'layers': [{'$GMImageLayer': '', '%Name': layer, 'blendMode': 0, 'displayName': 'default', 'isLocked': False, 'name': layer,
                    'opacity': 100.0, 'resourceType': 'GMImageLayer', 'resourceVersion': '2.0', 'visible': True}],
        'name': spr, 'nineSlice': None, 'origin': 9 if (ox, oy) != (0, 0) else 0,
        'parent': parent(group, f'Sprites/{group}'),
        'preMultiplyAlpha': False, 'resourceType': 'GMSprite', 'resourceVersion': '2.0',
        'sequence': {
            '$GMSequence': 'v1', '%Name': spr, 'autoRecord': True, 'backdropHeight': 768, 'backdropImageOpacity': 0.5,
            'backdropImagePath': '', 'backdropWidth': 1366, 'backdropXOffset': 0.0, 'backdropYOffset': 0.0,
            'events': store('MessageEventKeyframe'), 'eventStubScript': None, 'eventToFunction': {}, 'length': float(len(ids)),
            'lockOrigin': False, 'moments': store('MomentsEventKeyframe'), 'name': spr, 'playback': 1, 'playbackSpeed': 20.0,
            'playbackSpeedType': 0, 'resourceType': 'GMSequence', 'resourceVersion': '2.0', 'showBackdrop': True,
            'showBackdropImage': False, 'timeUnits': 1,
            'tracks': [{'$GMSpriteFramesTrack': '', 'builtinName': 0, 'events': [], 'inheritsTrackColour': True, 'interpolation': 1,
                        'isCreationTrack': False,
                        'keyframes': {'$KeyframeStore<SpriteFrameKeyframe>': '', 'Keyframes': keys,
                                      'resourceType': 'KeyframeStore<SpriteFrameKeyframe>', 'resourceVersion': '2.0'},
                        'modifiers': [], 'name': 'frames', 'resourceType': 'GMSpriteFramesTrack', 'resourceVersion': '2.0',
                        'spriteId': None, 'trackColour': 0, 'tracks': [], 'traits': 0}],
            'visibleRange': None, 'volume': 1.0, 'xorigin': ox, 'yorigin': oy,
        },
        'swatchColours': None, 'swfPrecision': 2.525, 'textureGroupId': {'name': 'Default', 'path': 'texturegroups/Default'},
        'type': 0, 'VTile': False, 'width': w,
    }), encoding='utf-8')
    return spr


def sprites():
    atlas = json.loads(re.search(r'ATLAS = (.*)', (ROOT / 'referencia/sprites.js').read_text(encoding='utf-8')).group(1).rstrip(';'))
    sheet = Image.open(ROOT / 'referencia/sprites.png').convert('RGBA')
    # Desenhos retocados à mão (origem/retoques/<desenho>_<quadro>.png) ficam por cima dos da folha
    for path in sorted((ROOT / 'origem/retoques').glob('*.png')):
        name, frame = path.stem.rsplit('_', 1)
        sheet.paste(Image.open(path).convert('RGBA'), tuple(atlas[name]['f'][int(frame)]))
    sheet.save(ROOT / 'referencia/sprites.png')
    shutil.rmtree(ROOT / 'sprites', ignore_errors=True)
    made = {}
    cut = lambda name: [sheet.crop((x, y, x + atlas[name]['w'], y + atlas[name]['h'])) for x, y in atlas[name]['f']]
    art = {name: cut(name) for name in atlas if name not in SKIP}
    art.update(menu.drawings(cut, [name for name in atlas if name.startswith('duck')]))
    # O fundo: cada camada é um sprite com quatro quadros, um por hora do dia
    skies = [fundo.layers(sky) for sky in range(4)]
    art.update({'fundo_' + same[0]['name']: [layer['im'] for layer in same] for same in zip(*skies)})
    layers = '\n'.join(f"\t\t{{ name: \"fundo_{la['name']}\", y: {la['y']}, speed: {la['speed']}, drift: {la.get('drift', 0)} }}," for la in skies[0])
    for name, frames in art.items():
        made[sprite(name, frames, folder(name))] = folder(name)
    # Um pixel branco, para pintar retângulos com a medida exata
    made[sprite('pixel', [Image.new('RGBA', (1, 1), (255, 255, 255, 255))], 'jogo')] = 'jogo'
    # O jogo pede os desenhos pelo nome; esta lista liga cada nome ao sprite
    lines = '\n'.join(f'\tfd_art_add("{name[4:]}", {name});' for name in sorted(made))
    out = ROOT / 'scripts/scr_sprites'
    out.mkdir(parents=True, exist_ok=True)
    (out / 'scr_sprites.gml').write_text(
        '// Feito por tools/gamemaker.py a partir dos desenhos: não editar à mão.\n\n'
        f'#macro VERSION {VERSION}\n\n'
        'function fd_art_init() {\n\tglobal.art = {};\n' + lines + '\n}\n\n'
        'function fd_layers() {\n\treturn [\n' + layers + '\n\t];\n}\n\n'
        'function fd_art_add(name, spr) {\n'
        '\tglobal.art[$ name] = { spr: spr, w: sprite_get_width(spr), h: sprite_get_height(spr), n: sprite_get_number(spr),\n'
        '\t\tox: sprite_get_xoffset(spr), oy: sprite_get_yoffset(spr) };\n}\n\n'
        'function fd_art(name) {\n\treturn global.art[$ name];\n}\n', encoding='utf-8')
    return made


EVENTS = {'Create_0': (0, 0), 'Step_0': (3, 0), 'Draw_64': (8, 64)}


def objects():
    made = []
    for path in sorted((ROOT / 'objects').glob('*/')):
        name = path.name
        events = [EVENTS[f.stem] for f in sorted(path.glob('*.gml'))]
        (path / f'{name}.yy').write_text(dump({
            '$GMObject': '', '%Name': name,
            'eventList': [{'$GMEvent': 'v1', '%Name': '', 'collisionObjectId': None, 'eventNum': num, 'eventType': kind, 'isDnD': False,
                           'name': '', 'resourceType': 'GMEvent', 'resourceVersion': '2.0'} for kind, num in events],
            'managed': True, 'name': name, 'overriddenProperties': [], 'parent': parent('Objects'), 'parentObjectId': None,
            'persistent': False, 'physicsAngularDamping': 0.1, 'physicsDensity': 0.5, 'physicsFriction': 0.2, 'physicsGroup': 1,
            'physicsKinematic': False, 'physicsLinearDamping': 0.1, 'physicsObject': False, 'physicsRestitution': 0.1,
            'physicsSensor': False, 'physicsShape': 1, 'physicsShapePoints': [], 'physicsStartAwake': True, 'properties': [],
            'resourceType': 'GMObject', 'resourceVersion': '2.0', 'solid': False, 'spriteId': None, 'spriteMaskId': None, 'visible': True,
        }), encoding='utf-8')
        made.append(name)
    return made


def scripts():
    made = []
    for path in sorted((ROOT / 'scripts').glob('*/')):
        name = path.name
        (path / f'{name}.yy').write_text(dump({
            '$GMScript': 'v1', '%Name': name, 'isCompatibility': False, 'isDnD': False, 'name': name, 'parent': parent('Scripts'),
            'resourceType': 'GMScript', 'resourceVersion': '2.0',
        }), encoding='utf-8')
        made.append(name)
    return made


def room(name, width, height, instances):
    """Uma sala só com o fundo preto e os objetos dados; o jogo desenha tudo o resto."""
    layer = {'effectEnabled': True, 'effectType': None, 'gridX': 8, 'gridY': 8, 'hierarchyFrozen': False, 'inheritLayerDepth': False,
             'inheritLayerSettings': False, 'inheritSubLayers': True, 'inheritVisibility': True, 'layers': [], 'properties': [],
             'resourceVersion': '2.0', 'userdefinedDepth': False, 'visible': True}
    made = [{
        '$GMRInstance': 'v4', '%Name': inst, 'colour': 4294967295, 'frozen': False, 'hasCreationCode': False, 'ignore': False,
        'imageIndex': 0, 'imageSpeed': 1.0, 'inheritCode': False, 'inheritedItemId': None, 'inheritItemSettings': False, 'isDnd': False,
        'name': inst, 'objectId': ref('objects', obj), 'properties': [], 'resourceType': 'GMRInstance', 'resourceVersion': '2.0',
        'rotation': 0.0, 'scaleX': 1.0, 'scaleY': 1.0, 'x': 0.0, 'y': 0.0,
    } for obj in instances for inst in ['inst_' + uid(name, obj)[:8].upper()]]
    view = {'hborder': 32, 'hport': 768, 'hspeed': -1, 'hview': 768, 'inherit': False, 'objectId': None, 'vborder': 32, 'visible': False,
            'vspeed': -1, 'wport': 1366, 'wview': 1366, 'xport': 0, 'xview': 0, 'yport': 0, 'yview': 0}
    out = ROOT / 'rooms' / name
    out.mkdir(parents=True, exist_ok=True)
    (out / f'{name}.yy').write_text(dump({
        '$GMRoom': 'v1', '%Name': name, 'creationCodeFile': '', 'inheritCode': False, 'inheritCreationOrder': False, 'inheritLayers': False,
        'instanceCreationOrder': [{'name': i['name'], 'path': f'rooms/{name}/{name}.yy'} for i in made],
        'isDnd': False,
        'layers': [
            {'$GMRInstanceLayer': '', '%Name': 'Instances', 'depth': 0, **layer, 'instances': made, 'name': 'Instances',
             'resourceType': 'GMRInstanceLayer'},
            {'$GMRBackgroundLayer': '', '%Name': 'Background', 'animationFPS': 15.0, 'animationSpeedType': 0, 'colour': 4278190080,
             'depth': 100, **layer, 'hspeed': 0.0, 'htiled': False, 'name': 'Background', 'resourceType': 'GMRBackgroundLayer',
             'spriteId': None, 'stretch': False, 'userdefinedAnimFPS': False, 'vspeed': 0.0, 'vtiled': False, 'x': 0, 'y': 0},
        ],
        'name': name, 'parent': parent('Rooms'), 'parentRoom': None,
        'physicsSettings': {'inheritPhysicsSettings': False, 'PhysicsWorld': False, 'PhysicsWorldGravityX': 0.0,
                            'PhysicsWorldGravityY': 10.0, 'PhysicsWorldPixToMetres': 0.1},
        'resourceType': 'GMRoom', 'resourceVersion': '2.0',
        'roomSettings': {'Height': height, 'inheritRoomSettings': False, 'persistent': False, 'Width': width},
        'sequenceId': None, 'views': [view] * 8,
        'viewSettings': {'clearDisplayBuffer': True, 'clearViewBackground': False, 'enableViews': False, 'inheritViewSettings': False},
        'volume': 1.0,
    }), encoding='utf-8')
    return name


def options():
    """Jogo novo: sem os modos de compatibilidade que a conversão do projeto de 2023 deixou ligados."""
    path = ROOT / 'options/main/options_main.yy'
    main = load(path)
    for key in ('option_legacy_json_parsing', 'option_legacy_number_conversion', 'option_legacy_other_behaviour',
                'option_legacy_primitive_drawing', 'option_collision_compatibility', 'option_copy_on_write_enabled'):
        main[key] = False
    path.write_text(dump(main), encoding='utf-8')
    path = ROOT / 'options/windows/options_windows.yy'
    windows = load(path)
    windows.update(option_windows_display_name='Flappy Duck', option_windows_product_info='Flappy Duck',
                   option_windows_description_info='Flappy Duck', option_windows_company_info='HelderZX',
                   option_windows_resize_window=True, option_windows_interpolate_pixels=False, option_windows_vsync=True)
    path.write_text(dump(windows), encoding='utf-8')
    # Browser: o jogo ocupa a página toda e amplia os pixels ele próprio
    path = ROOT / 'options/html5/options_html5.yy'
    html5 = load(path)
    html5.update(option_html5_browser_title='Flappy Duck', option_html5_interpolate_pixels=False,
                 option_html5_usebuiltinparticles=False, option_html5_localrunalert=False, option_html5_allow_fullscreen=True,
                 option_html5_centregame=False, option_html5_scale=0, option_html5_usesplash=False)
    path.write_text(dump(html5), encoding='utf-8')
    # Android: a mesma identidade da app que já existe, sempre ao alto, com o ícone do jogo
    path = ROOT / 'options/android/options_android.yy'
    android = load(path)
    android.update(
        option_android_display_name='Flappy Duck', option_android_version=f'1.10.{VERSION}.{11 + VERSION}',
        option_android_package_domain='com', option_android_package_company='helderzx', option_android_package_product='flappyduck',
        option_android_orient_portrait=True, option_android_orient_portrait_flipped=False,
        option_android_orient_landscape=False, option_android_orient_landscape_flipped=False,
        option_android_arch_arm64=True, option_android_arch_armv7=True, option_android_arch_x86_64=True,
        option_android_interpolate_pixels=False, option_android_scale=0, option_android_gamepad_support=False,
        option_android_permission_bluetooth=False, option_android_permission_internet=False,
        option_android_splashscreen_background_colour=0xFF38260A, option_android_tv_isgame=False,
        option_android_icon_adaptive_generate=False,
        # As versões das ferramentas Android instaladas neste computador
        option_android_tools_from_version=False, option_android_build_tools='36.0.0', option_android_support_lib='36.0.0',
        option_android_compile_sdk='36', option_android_target_sdk='36', option_android_minimum_sdk='24')
    path.write_text(dump(android), encoding='utf-8')
    icon = Image.open(ROOT / 'referencia/icon-512.png').convert('RGBA')
    sizes = {'ldpi': 36, 'mdpi': 48, 'hdpi': 72, 'xhdpi': 96, 'xxhdpi': 144, 'xxxhdpi': 192}
    for kind, factor in (('icons', 1), ('icons_adaptive', 2.25), ('icons_adaptivebg', 2.25)):
        (path.parent / kind).mkdir(exist_ok=True)
        for name, size in sizes.items():
            side = round(size * factor)
            # O ícone adaptável é cortado em círculo pelo telemóvel; o pato cabe na zona que fica
            if kind == 'icons_adaptivebg':
                image = Image.new('RGBA', (side, side), (0, 107, 172, 255))
            else:
                image = icon.resize((side, side), Image.LANCZOS)
            image.save(path.parent / kind / f'{name}.png')


def extensions():
    """Cada pasta em extensions/ tem um ficheiro JavaScript, só para o browser: regista as funções que lá estão."""
    made = []
    for path in sorted((ROOT / 'extensions').glob('*/*.js')):
        name = path.parent.name
        found = re.findall(r'^function (\w+)\((.*?)\)', path.read_text(encoding='utf-8'), re.M)
        functions = [{
            '$GMExtensionFunction': '', '%Name': fn, 'argCount': len(args.split(',')) if args.strip() else 0,
            'args': [2] * (len(args.split(',')) if args.strip() else 0),
            'documentation': '', 'externalName': fn, 'help': f'{fn}({args})', 'hidden': False, 'kind': 5, 'name': fn,
            'resourceType': 'GMExtensionFunction', 'resourceVersion': '2.0', 'returnType': 2,
        } for fn, args in found]
        (path.parent / f'{name}.yy').write_text(dump({
            '$GMExtension': '', '%Name': name, 'androidactivityinject': '', 'androidclassname': '', 'androidcodeinjection': '',
            'androidinject': '', 'androidmanifestinject': '', 'androidPermissions': [], 'androidProps': False, 'androidsourcedir': '',
            'author': '', 'classname': '', 'copyToTargets': 32, 'description': '', 'exportToGame': True, 'extensionVersion': '1.0.0',
            'files': [{
                '$GMExtensionFile': '', '%Name': path.name, 'constants': [], 'copyToTargets': 32, 'filename': path.name, 'final': '',
                'functions': functions, 'init': '', 'kind': 5, 'name': path.name, 'order': [], 'origname': '', 'ProxyFiles': [],
                'resourceType': 'GMExtensionFile', 'resourceVersion': '2.0', 'uncompress': False, 'usesRunnerInterface': False,
            }],
            'gradleinject': '', 'hasConvertedCodeInjection': True, 'helpfile': '', 'HTML5CodeInjection': '', 'html5Props': False,
            'IncludedResources': [], 'installdir': '', 'iosCocoaPodDependencies': '', 'iosCocoaPods': '', 'ioscodeinjection': '',
            'iosdelegatename': '', 'iosplistinject': '', 'iosProps': False, 'iosSystemFrameworkEntries': [],
            'iosThirdPartyFrameworkEntries': [], 'license': '', 'maccompilerflags': '', 'maclinkerflags': '', 'macsourcedir': '',
            'name': name, 'options': [], 'optionsFile': 'options.json', 'packageId': '', 'parent': parent('Extensions'),
            'productId': '', 'resourceType': 'GMExtension', 'resourceVersion': '2.0', 'sourcedir': '', 'supportedTargets': -1,
            'tvosclassname': None, 'tvosCocoaPodDependencies': '', 'tvosCocoaPods': '', 'tvoscodeinjection': '',
            'tvosdelegatename': None, 'tvosmaccompilerflags': '', 'tvosmaclinkerflags': '', 'tvosplistinject': '', 'tvosProps': False,
            'tvosSystemFrameworkEntries': [], 'tvosThirdPartyFrameworkEntries': [],
        }), encoding='utf-8')
        made.append(name)
    return made


def sounds():
    """A música do menu, feita por tools/musica.py: um som do GameMaker em OGG, aberto em memória ao carregar,
    para dar a volta sem falha. Os efeitos não são ficheiros: o jogo faz-os ao arrancar (scripts/scr_som)."""
    made = []
    for folder in sorted((ROOT / 'sounds').glob('snd_musica_*')):
        full = folder.name
        assert (folder / f'{full}.ogg').exists(), f'falta a música em {full}: corre tools/musica.py'
        (folder / f'{full}.yy').write_text(dump({
            '$GMSound': 'v1', '%Name': full,
            'audioGroupId': {'name': 'audiogroup_default', 'path': 'audiogroups/audiogroup_default'},
            'bitDepth': 1, 'bitRate': 160, 'compression': 2, 'conversionMode': 0, 'duration': 0,
            'exportDir': '', 'name': full, 'parent': parent('Sounds'), 'preload': False, 'resourceType': 'GMSound',
            'resourceVersion': '2.0', 'sampleRate': 44100, 'soundFile': f'{full}.ogg', 'type': 1, 'volume': 1.0,
        }), encoding='utf-8')
        made.append(full)
    return made


def project(made_sprites, made_objects, made_scripts, made_extensions, rooms, made_sounds):
    path = ROOT / 'FlappyDuck.yyp'
    yyp = load(path)
    group = lambda name, at: {'$GMFolder': '', '%Name': name, 'folderPath': f'folders/{at}.yy', 'name': name,
                              'resourceType': 'GMFolder', 'resourceVersion': '2.0'}
    top = ['Animation Curves', 'Extensions', 'Fonts', 'Notes', 'Objects', 'Paths', 'Rooms', 'Scripts', 'Sequences', 'Shaders',
           'Sounds', 'Sprites', 'Tile Sets', 'Timelines']
    yyp['Folders'] = [group(n, n) for n in top] + [group(g, f'Sprites/{g}') for g in sorted(set(made_sprites.values()))]
    yyp['resources'] = [{'id': ref(kind, name)} for kind, names in
                        (('extensions', made_extensions), ('objects', made_objects), ('rooms', rooms), ('scripts', made_scripts),
                         ('sounds', made_sounds), ('sprites', sorted(made_sprites)))
                        for name in names]
    yyp['RoomOrderNodes'] = [{'roomId': ref('rooms', name)} for name in rooms]
    yyp['MetaData']['IDEVersion'] = IDE
    # Sem recorte automático: o jogo desenha pedaços de sprites e conta com as medidas originais
    yyp['TextureGroups'][0]['autocrop'] = False
    path.write_text(dump(yyp), encoding='utf-8')
    (ROOT / 'FlappyDuck.resource_order').write_text(dump({'FolderOrderSettings': [], 'ResourceOrderSettings': []}), encoding='utf-8')


if __name__ == '__main__':
    made = sprites()
    files = sounds()
    objs, scrs, exts = objects(), scripts(), extensions()
    rooms = [room('rm_game', 216, 384, ['obj_game'])]
    options()
    project(made, objs, scrs, exts, rooms, files)
    print(f'{len(made)} sprites, {len(files)} sons, {len(objs)} objetos, {len(scrs)} scripts, {len(rooms)} sala')
