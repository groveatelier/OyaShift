# Nana-shiki Layer module 2026/12/29
# Layer key と HoldTap キーを実装する

from kmk.keys import KC, Key, make_argumented_key
from kmk.utils import Debug

debug = Debug(__name__)

class LayerKey(Key):
    def __init__(self, layer, key=None, **kwargs):
        super().__init__(**kwargs)
        self.layer = layer
        self.key = key

class HoldTapKeyState:
    def __init__(self, timeout_key, *args, **kwargs):
        self.timeout_key = timeout_key
        self.args = args
        self.kwargs = kwargs
        self.activated = 0

class HoldTapKey(Key):
    def __init__(
        self,
        tap,
        hold,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.tap = tap
        self.hold = hold
        self.prefer_hold = True

class HTLayers():
    def __init__(self):
        # HoldTap
        self.key_buffer = []
        self.key_states = {}
        self.tap_time = 300
        make_argumented_key(
            names=('HT',),
            constructor=HoldTapKey,
            on_press=self.ht_pressed,
            on_release=self.ht_released,
        )

        # Layers
        make_argumented_key(
            names=('MO',),
            constructor=LayerKey,
            on_press=self._mo_pressed,
            on_release=self._mo_released,
        )
        make_argumented_key(
            names=('LM',),
            constructor=LayerKey,
            on_press=self._lm_pressed,
            on_release=self._lm_released,
        )
        make_argumented_key(
            names=('TG',),
            constructor=LayerKey,
            on_press=self._tg_pressed,
        )

    def _mo_pressed(self, key, keyboard, *args, **kwargs):
        self.activate_layer(keyboard, key.layer)

    def _mo_released(self, key, keyboard, *args, **kwargs):
        self.deactivate_layer(keyboard, key.layer)

    def _lm_pressed(self, key, keyboard, *args, **kwargs):
        keyboard.hid_pending = True
        keyboard.keys_pressed.add(key.key)
        self.activate_layer(keyboard, key.layer)

    def _lm_released(self, key, keyboard, *args, **kwargs):
        keyboard.hid_pending = True
        keyboard.keys_pressed.discard(key.key)
        self.deactivate_layer(keyboard, key.layer)

    def _tg_pressed(self, key, keyboard, *args, **kwargs):
        # レイヤーのトグル
        if key.layer in keyboard.active_layers:
            self.deactivate_layer(keyboard, key.layer)
        else:
            self.activate_layer(keyboard, key.layer)

    def _print_debug(self, keyboard):
        if debug.enabled:
            debug(f'active_layers={keyboard.active_layers}')

    def activate_layer(self, keyboard, layer, idx=None):
        if idx is None:
            keyboard.active_layers.insert(0, layer)
        else:
            keyboard.active_layers[idx] = layer
        self._print_debug(keyboard)

    def deactivate_layer(self, keyboard, layer):
        # 同じレイヤーが複数個存在することがあることを考慮
        # 指定レイヤーが無い場合スライドCTLを考慮して
        if len(keyboard.active_layers) > 1:
            try:
                idx = keyboard.active_layers.index(layer)
                del keyboard.active_layers[idx]
            except ValueError:
                rml = keyboard.active_layers.pop(0)
                if debug.enabled:
                    debug(f'deactive_layer: top layer {rml} removed')
        self._print_debug(keyboard)

    def ht_pressed(self, key, keyboard, *args, **kwargs):
        timeout_key = keyboard.set_timeout( 
            self.tap_time,
            lambda: self.on_tap_time_expired(key, keyboard),
        )
        self.key_states[key] = HoldTapKeyState(timeout_key, *args, **kwargs)

    def ht_released(self, key, keyboard, *args, **kwargs):
        if key not in self.key_states:
            return
        state = self.key_states[key]
        if state.timeout_key is not None:
            keyboard.cancel_timeout(state.timeout_key)
        if state.activated == 0: # Tap
            # Tap の場合 press release を送る
            self.ht_activate_tap(key, keyboard)
        elif state.activated == 2: # Hold
            # Hold key の解除
            self.ht_hold_release(key, keyboard)
        del self.key_states[key]

    def ht_activate_tap(self, key, keyboard):
        if debug.enabled:
            debug('ht_activate_tap')
        keyboard.resume_process_key(self, key.tap, True)
        keyboard.resume_process_key(self, key.tap, False)

    def ht_hold_release(self, key, keyboard):
        if debug.enabled:
            debug('ht_hold_release')
        keyboard.resume_process_key(self, key.hold, False)

    def on_tap_time_expired(self, key, keyboard):
        if key not in self.key_states:
            return
        state = self.key_states[key]
        state.timeout_key = None # Timer終了
        state.activated = 2 # Holdに
        keyboard.resume_process_key(self, key.hold, True)
    
    # 直Hold対応用
    def process_key(self, keyboard, key, is_pressed, int_coord):
        if is_pressed:
            direct_hold = False
            for htkey, state in self.key_states.items():
                if htkey != key:
                    if state.timeout_key != None and state.activated != 2:
                        # 直Hold確定
                        keyboard.cancel_timeout(state.timeout_key)
                        self.on_tap_time_expired(htkey, keyboard)
                        direct_hold = True
                        keyboard.resume_process_key(self, key, is_pressed, int_coord)
            if direct_hold:
                return None
        return key
