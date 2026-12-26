'''Adds Nana-shiki keys'''

from kmk.keys import KeyboardKey, ConsumerKey, MouseKey, KC, make_key

class NanaKeys():
    def __init__(self):
        # International
        codes = (
            (50, ('NONUS_HASH', 'NUHS')),
            (101, ('APP', 'APPLICATION', 'SEL', 'WINMENU')),
            (135, ('INT1', 'RO')),
            (136, ('INT2', 'KANA')),
            (137, ('INT3', 'JYEN')),
            (138, ('INT4', 'HENK')),
            (139, ('INT5', 'MHEN')),
            (144, ('LANG1',)),      
            (145, ('LANG2',)),
            (146, ('LANG3',)),
            (147, ('LANG4',)),
            (148, ('LANG5',)),
        )
        for code, names in codes:
            make_key(names=names, constructor=KeyboardKey, code=code)

        mcodes = (
            (0xE2, ('AUDIO_MUTE', 'MUTE')),
            (0xE9, ('AUDIO_VOL_UP', 'VOLU')),
            (0xEA, ('AUDIO_VOL_DOWN', 'VOLD')),
            (0x6F, ('BRIGHTNESS_UP', 'BRIU')),
            (0x70, ('BRIGHTNESS_DOWN', 'BRID')),
            (0x192, ('APP2',)),
            (0x194, ('APP1',)),
            (0x224, ('BROW_BACK', 'BWBK')),
            (0x225, ('BROW_FOWARD', 'BWFD')),
        )
        for code, names in mcodes:
            make_key(names=names, constructor=ConsumerKey, code=code)

        mocodes = (
            (0x01, ('MB_LMB',)),
            (0x02, ('MB_RMB',)),
            (0x04, ('MB_MMB',)),
        )
        for code, names in mocodes:
            make_key(names=names, constructor=MouseKey, code=code)

        # Remap for JIS keybord
        KC.CIRC = KC.EQL  # ^
        KC.AT = KC.LBRC  # @
        KC.LBRC = KC.RBRC  # [
        KC.EISU = KC.CAPS  # Eisū (英数)
        KC.COLN = KC.QUOT  # :
        KC.LCBR = KC.LSFT(KC.RBRC)  # {
        KC.RBRC = KC.NUHS  # ]
        KC.BSLS = KC.INT1  # (backslash)
        KC.PLUS = KC.LSFT(KC.SCLN)
        KC.TILD = KC.LSFT(KC.EQL)  # ~
        KC.GRV = KC.LSFT(KC.AT)  # `
        KC.DQUO = KC.LSFT(KC.N2)  # "
        KC.AMPR = KC.LSFT(KC.N6)  # &
        KC.ASTR = KC.LSFT(KC.QUOT)  # *
        KC.QUOT = KC.LSFT(KC.N7)  # '
        KC.LPRN = KC.LSFT(KC.N8)  # (
        KC.RPRN = KC.LSFT(KC.N9)  # )
        KC.EQL = KC.LSFT(KC.MINS)  # =
        KC.PIPE = KC.LSFT(KC.INT3)  # |
        KC.RCBR = KC.LSFT(KC.NUHS)  # }
        KC.LABK = KC.LSFT(KC.COMM)  # <
        KC.RABK = KC.LSFT(KC.DOT)  # >
        KC.QUES = KC.LSFT(KC.SLSH)  # ?
        KC.UNDS = KC.LSFT(KC.INT1)  # _