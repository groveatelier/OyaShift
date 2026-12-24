# ===================================================================
# 七式四型 (KMK_Firmware) 2026/12/24 [Layout15] quietgrobeatelier
# ===================================================================
import supervisor
supervisor.runtime.autoreload = False
import board
import analogio
import digitalio
import microcontroller
import usb_hid
import time
import gc

from adafruit_hid.mouse import Mouse
from adafruit_hid.consumer_control import ConsumerControl
from adafruit_hid.consumer_control_code import ConsumerControlCode

from kmk.extensions.RGB import RGB, AnimationModes
from kmk.extensions.lock_status import LockStatus
from kmk.kmk_keyboard import KMKKeyboard
from kmk.keys import KC, make_key
from kmk.extensions.media_keys import MediaKeys
from kmk.extensions.international import International
from kmk.modules import Module
from kmk.scanners import DiodeOrientation
from kmk.modules.mouse_keys import MouseKeys
from kmk.modules.layers import Layers
from kmk.modules.holdtap import HoldTap  

# かな情報
kanainfo = [
    ['c2','.DOT','xa','.QUES'],['c3','ka','e','ga'],['c4','ta','ri','da'],['c5','ko','xya','go'],['c6','sa','re','za'],
    ['c7','ra','pa','yo'],['c8','ti','di','ni'],['c9','ku','gu','ru'],['ca','tu','du','ma'],['cb','.COMM','pi','xe'],
    ['b2','u','wo','vu'],['b3','si','a','zi'],['b4','te','na','de'],['b5','ke','xyu','ge'],['b6','se','mo','ze'],
    ['b7','ha','ba','mi'],['b8','to','do','o'],['b9','ki','gi','no'],['ba','i','po','xyo'],['bb','nn','.LABK','xtu'],
    ['a2','.DOT','xu','kigou'],['a3','hi','.MINS','bi'],['a4','su','ro','zu'],['a5','hu','ya','bu'],['a6','he','xi','be'],
    ['a7','me','pu','nu'],['a8','so','zo','yu'],['a9','ne','pe','mu'],['aa','ho','bo','wa'],['ab','.SLSH','.RABK','xo'],
]

# KeyAgent クラス
class KeyAgent():
    def __init__(self) -> None:
        self.used9 = []
        self.akey = None
    
    def search_key(self, info, key):
        self.akey = None
        for ags in info:
            if key == ags[0]:
                self.akey = ags[1]
                return True
        return False

    def search_in(self, layer, int_coord):
        global AgentKeyinfo
        for info in AgentKeyinfo:
            if layer in info[0]:
                if self.search_key(info[1],int_coord):
                    break
        if self.akey is not None:
            self.used9.append(int_coord)
        return self.akey
    
    def search_out(self, int_coord):
        global AgentKeyinfo
        if int_coord in self.used9:
            for info in AgentKeyinfo:
                if self.search_key(info[1],int_coord):
                    self.used9.remove(int_coord)
                    break
            return self.akey
        return None
    
# Wheel クラス
class Wheel():
    def __init__(self) -> None:
        # --- wheel GPIO ピンの設定 (内部プルアップ) ---
        self.arm = digitalio.DigitalInOut(board.GP18)
        self.arm.direction = digitalio.Direction.INPUT
        self.arm.pull = digitalio.Pull.UP
        self.phase = digitalio.DigitalInOut(board.GP19)
        self.phase.direction = digitalio.Direction.INPUT
        self.phase.pull = digitalio.Pull.UP
        self.prea = True

    def is_rotate(self) -> int:
        def _get_dir(cur):
            if self.dir != cur:
                if self.chg:
                    self.dir = cur
                else:
                    self.chg = True
            else:
                self.chg = False
            return
        phs = self.phase.value
        arm = self.arm.value
        dirc = 0
        if self.prea != arm:
            dirc = -1 if arm == phs else 1
            self.prea = arm
        return dirc

# Hookの為だけの継承クラス
class NanaKeyboard(KMKKeyboard):
    def __init__(self) -> None:
        super().__init__()
        self.key_time = -1
        self.prev_layer = 8
        self.gc_exec = False
        self.stick_md = True
        self.lock_status = None
        self.prev_color = None
        self.cycle_count = 0
        self.ime_mode = 0
        self.altkey = False
        self.sftkey = False
        self.sfthold = False
        self.delayBuf = []
        self.keyQueue = []
        self.senkokey = [0,None]
        self.winled = 0
        self.kanaon = True
        self.kana_on = None
        self.kana_off = None
        # --- GPIO OS切り替えピンの設定 (内部プルアップ) ---
        self.os_switch = digitalio.DigitalInOut(board.GP16)
        self.os_switch.direction = digitalio.Direction.INPUT
        self.os_switch.pull = digitalio.Pull.UP
        self.pre_os = self.os_switch.value
        self.os = 0 if self.pre_os is False else 1 # 0 - win, 1 - Chrome
        self.pre_os = self.os
        # --- GP25 青色LEDの設定 (デジタル出力) ---
        self.blue_led = digitalio.DigitalInOut(microcontroller.pin.GPIO25)
        self.blue_led.direction = digitalio.Direction.OUTPUT
        self.blue_led.value = False  # 初期状態は消灯
        # YD-RP2040 オンボードRGB LEDの設定 (GP23)
        self.rgb = RGB(
            pixel_pin=board.GP23,
            num_pixels=1,
            val_limit=100,  # 明るさの上限 (0〜255) ※直視で眩しすぎないよう100程度に抑制
            animation_mode=AnimationModes.STATIC,
        )
        self.kage = KeyAgent()

    def set_moassi(self, is_press, int_coord):
        is_hit = False
        if int_coord in (24, 30):
            is_hit = True
            self.sftkey = True if is_press else False
        else:
            if int_coord in (14, 40):
              self.altkey = True if is_press else False
            if not is_press and int_coord != None:
                self.ime_mode = 0
                self.gc_exec = False
        return is_hit

    def kana_time(self, spend_time):
        if self.senkokey[1] is not None and spend_time > .08: # 80ms以上
            self.push_kana9()

    def push_kana9(self):
        moji = self.senkokey[1][self.senkokey[0]]
        if len(moji) > 0:
            if moji[0] == '.':
                key_code = getattr(KC, moji[1:], None)
                self.keyQueue.append(key_code)
            else:
                if self.altkey and moji[0] == 'h':
                    moji = 'p' + moji[1]
                for char in moji:
                    key_code = getattr(KC, char, None)
                    if key_code:
                        self.keyQueue.append(key_code)
        self.senkokey[1] = None

    def oya_pressed(self, oyaid):
        self.senkokey[0] = oyaid
        if self.senkokey[1] is not None:
            self.push_kana9()
        if self.ime_mode == 1 and oyaid == 2:
            self.ime_mode = 256
        elif oyaid == 1 and self.ime_mode:
            self.ime_mode = 128
        else:
            self.ime_mode = oyaid

    def oya_released(self):
        self.senkokey[0] = 0
    
    def process_key(
        self, key: Key, is_pressed: bool, int_coord: Optional[int] = None
    ) -> None:
        def sel_sftkey(int_coord):
            sftkey = KC.LSFT if int_coord == 30 else KC.RSFT
            return sftkey
        def is_layer_key(int_coord):
            return int_coord in (23,31,32,34)
        self.key_time = -1
        if self.set_moassi(is_pressed, int_coord):
            agentshift = sel_sftkey(int_coord)
            if is_pressed:
                key.on_press(self, int_coord)
                if self.prev_layer != 1:
                    self.delayBuf.append([agentshift,int_coord])
                return None
            elif self.sfthold:
                key = agentshift
                self.sfthold = False
            elif len(self.delayBuf) > 0:
                self.delayBuf = []
        if int_coord != None and self.prev_layer != 1 and not is_layer_key(int_coord):
            if is_pressed:
                if len(self.delayBuf) > 0:
                    agent = self.kage.search_in(self.prev_layer, int_coord)
                    if agent is not None:
                        key = agent # 代わりがあれば置き換え
                    else:
                        self.delayBuf.append([key,int_coord]) # 今のキーを9
                        key, int_coord = self.delayBuf.pop(0) # 9されたシフトに書き換え
                        self.sfthold = True
            else:
                agent = self.kage.search_out(int_coord)
                if agent is not None:
                    key = agent
        return super().process_key(
            key,
            is_pressed,
            int_coord
        )

    def _main_loop(self) -> None:
        super()._main_loop()
        self.key_idle_check()

    def key_idle_check(self):
        self.cycle_count += 1
        self.cycle_count &= 0xffff
        # OS スイッチの変更確認
        if self.pre_os != self.os_switch.value:
            self.pre_os = self.os_switch.value
            self.OS_tggle()
            return
        # Layer が異なるなら、RGB LED処理へ
        if self.active_layers[0] != self.prev_layer:
            self.prev_layer = self.active_layers[0]
            self.key_time = -1
            self.color_led()
            return
        # key_time が初期化なら終了
        if self.key_time < 0:
            self.key_time = time.monotonic()
            return

        # 経過時間を算出
        spend_time = time.monotonic() - self.key_time

        # IME mode 設定
        def set_ime_mode(onoff):
            self.kana_mode_sw(onoff)
            self.ime_mode = 0
        if self.ime_mode != 0:
            if self.ime_mode == 256 and spend_time > 0.18:
                set_ime_mode(True)
            elif self.ime_mode == 128:
                set_ime_mode(False)
            elif spend_time > 0.5:
                self.ime_mode = 0

        # Windows LED 制御
        if self.winled:
            subcyl = self.cycle_count & 0x3ff
            if self.winled & 1:
                if subcyl == 1:
                    self.blue_led.value = True
                elif subcyl == 80:
                    self.blue_led.value = False
            if self.winled & 2:
                if subcyl in (160, 320):
                    self.blue_led.value = True
                elif subcyl in (240, 400):
                    self.blue_led.value = False

        # Power Save 判断
        if spend_time > 608:
            self.rgb.set_rgb_fill((0,0,0))
            self.rgb.show()
            time.sleep(0.6)
            self.rgb.set_rgb_fill(self.prev_color)
            self.rgb.show()

        # 処理間引き 4
        if self.cycle_count & 3 != 0:
            return
        
        # key Queue 吐き出し
        if len(self.keyQueue) > 0:
            self.tap_key(self.keyQueue[0])
            self.keyQueue.pop(0)
        if self.sfthold and len(self.delayBuf) > 0:
            super().process_key(self.delayBuf[0][0],True,self.delayBuf[0][1])
            self.delayBuf.pop(0)

        # かな出力
        self.kana_time(spend_time)

        # 処理間引き 512
        if self.cycle_count & 0x1FF != 0:
            return

        # GC 実施要か判断
        if self.gc_exec is False and spend_time > 1:
            self.blue_led.value = True
            # 時間経過した時の処理
            mem_before = gc.mem_free()
            gc.collect()
            mem_after = gc.mem_free()
            print(f"[GC] {mem_before} -> {mem_after}")
            self.gc_exec = True  # GC実施フラグ
            self.blue_led.value = False
            return

        # Layer 固着判断
        if spend_time > 16 and self.prev_layer > 2:
            self.blue_led.value = True
            self.release_stack()
            self.blue_led.value = False

        # かなEnable表示
        if not self.kanaon:
            self.blue_led.value = True if self.cycle_count & 0x200 else False

    def release_stack(self):
        print('- reset TapHold -')
        self.keys_pressed.clear()   # PCへ送信中のHIDキーコードリストをクリア
        self._coordkeys_pressed.clear() # マクロキー等スタック状態をクリア
        # 各モジュールの内部状態をリセット
        for module in self.modules:
            # HoldTap / Layers モジュールの状態クリア
            if hasattr(module, 'key_states') and isinstance(module.key_states, (dict, list, set)):
                module.key_states.clear()
        # レイヤーを基本（0番）に強制リセット
        self.active_layers = [0]

    def color_led(self):
        # Layer及びOS情報をもとにLEDを設定
        cur_rgb = [0,0,0]
        self.winled = 0
        cur_layer = self.active_layers[0] if self.active_layers else 0
        if cur_layer == 0:
            if self.os:
                cur_rgb[1] = 8
            else:
                cur_rgb[0] = 16
                if self.lock_status.get_caps_lock():
                    self.winled = 1
                if self.lock_status.get_scroll_lock():
                    self.winled += 2
        elif cur_layer in (4,5):
            if self.kanaon:
                cur_rgb = [0,24,32]
            else:
                cur_rgb = [0,0,0]
        elif cur_layer == 1:
            cur_rgb = [32,24,32]
        elif cur_layer == 3:
            cur_rgb = [32,24,0]
        elif cur_layer == 6:
            cur_rgb = [32,0,32]
        else:
            cur_rgb = [0,0,32]
        if not self.stick_md:
            cur_rgb[2] += 48
        target_color = tuple(cur_rgb)
        if self.prev_color != target_color:
            self.prev_color = target_color
            self.rgb.set_rgb_fill(target_color)
            self.rgb.show()

    def OS_tggle(self):
        self.os = 0 if self.os else 1
        self.release_stack()
        self.color_led()

    def kana_mode_sw(self, kanamode):
        if 0 in self.active_layers:
            if 1 in self.active_layers:
                self.active_layers.remove(1)
            if kanamode:
                if self.kanaon:
                    self.active_layers.insert(0, 1)
                self.keyQueue.append(self.kana_on[self.os])
            else:
                self.keyQueue.append(self.kana_off[self.os])
        else:
            print('Layer error & Force recover')
            self.release_stack()

    def toggle_kana_enable(self):
        self.kanaon = not self.kanaon
        self.prev_layer = 8 # LED表示変更
        if self.kanaon is False:
            self.kana_mode_sw(False)

# アナログスティック
class AnalogStick:
    def __init__(self):
        # アナログスティック (GP26, GP27) 予備PIN GP28, GP29
        self.stick_x = analogio.AnalogIn(board.GP26)
        self.stick_y = analogio.AnalogIn(board.GP27)
        self.init_parm()
        self.error = self.init_diag()

    def init_parm(self):
        self.deadzone = [1800,1800]
        self.asense = [1200,1200]
        self.amid = [33700,33700]
        self.amax = [12000,12000]
        self.amin = [-14000,-14000]
        self.move_cycle = 32

    def init_diag(self):
        self.error = False
        moved, x, y = self.get_move_value()
        return moved

    def get_value(self):
        x_val = self.amid[0] - self.stick_x.value
        y_val = self.amid[1] - self.stick_y.value
        return x_val, y_val

    # アナログステック調整ルーチン
    def analog_adjust(self):
        def cal_maxmin(xy):
            return int((self.amax[xy] - self.amid[xy] - self.deadzone[xy])/12), int((self.amid[xy] - self.amin[xy] - self.deadzone[xy])/12)
        x_sense = cal_maxmin(0)
        y_sense = cal_maxmin(1)
        self.asense = [int((x_sense[0]+x_sense[1])/2), int((y_sense[0]+y_sense[1])/2)]
        #print(f'ave sense: {self.asense}')

    # Calibration
    def analog_calibration(self):
        Nana.blue_led.value = True # LED 操作
        print(f'Max:{self.amax}, Min:{self.amin}')
        time.sleep(0.5)
        # 最小最大値のリセット
        self.init_parm()
        # 中心値の計測
        ax = self.stick_x.value
        ay = self.stick_y.value
        cmax = [ ax, ay ]
        cmin = [ ax, ay ]
        for _ in range(64):
            ax = self.stick_x.value
            ay = self.stick_y.value
            cmax[0] = ax if ax > cmax[0] else cmax[0]
            cmax[1] = ay if ay > cmax[1] else cmax[1]
            cmin[0] = ax if ax < cmin[0] else cmin[0]
            cmin[1] = ay if ay < cmin[1] else cmin[1]
            time.sleep(0.08)
        x_bre = cmax[0] - cmin[0]
        y_bre = cmax[1] - cmin[1]
        self.amid = [int(x_bre/2 + cmin[0]), int(y_bre/2 + cmin[1])]
        self.deadzone = [x_bre+1600, y_bre+1600]
        print(f'cx max-min, cy max-min: {x_bre}, {y_bre}')
        print(f'center, deadzone: {self.amid}, {self.deadzone}')
        self.analog_adjust()
        self.error = self.init_diag()
        Nana.blue_led.value = False # LED 操作

    # 最大最小値の更新
    def analog_minmax(self, xval, yval):
        if xval > self.amax[0]:
            self.amax[0] = int((self.amax[0] + xval)/2)
            self.analog_adjust()
        elif xval < self.amin[0]:
            self.amin[0] = int((self.amin[0] + xval)/2)
            self.analog_adjust()
        if yval > self.amax[1]:
            self.amax[1] = int((self.amax[1] + yval)/2)
            self.analog_adjust()
        elif yval < self.amin[1]:
            self.amin[1] = int((self.amin[1] + yval)/2)
            self.analog_adjust()

    def get_move_value(self):
        def cal_value(cv, xy):
            ccv = int((cv - (self.deadzone[xy] if cv > 0 else - self.deadzone[xy])) / self.asense[xy])
            ccv = ccv - 1 if ccv >= 2 else (ccv + 1 if ccv <= -2 else ccv)
            return ccv           

        if self.error:
            return False, 0, 0

        xval, yval = self.get_value()
        xx = 0
        yy = 0
        absx = abs( xval )
        absy = abs( yval )
        moved = False

        if absx > self.deadzone[0]:
            #print(f'absx:{absx} > {self.deadzone[0]}')
            xx = cal_value( xval, 0 )
        if absy > self.deadzone[1]:
            #print(f'absx:{absy} > {self.deadzone[1]}')
            yy = cal_value( yval, 1 )
        if xx != 0 or yy != 0:
            if Nana.cycle_count % (self.move_cycle >> 1) == 0:
                if self.move_cycle >= 4:
                    self.move_cycle -= 1
                moved  = True
                self.analog_minmax( xval, yval )
        else:
            self.move_cycle = 32
        return moved, xx, yy

# -------------------------------------------------------------------
# 1. 基本設定
# -------------------------------------------------------------------
# キーボード本体のインスタンス化
Nana = NanaKeyboard()

# keymap_jp を読む前に International 拡張を登録する
Nana.extensions.append(International())
import kmk.extensions.keymap_extras.keymap_jp

# 行（Rows）ピンの指定: Pin0 〜 Pin7
Nana.row_pins = (
    board.GP0,
    board.GP1,
    board.GP2,
    board.GP3,
    board.GP4,
    board.GP5,
    board.GP6,
    board.GP7,
)
# 列（Columns）ピンの指定: Pin8 〜 Pin14
Nana.col_pins = (
    board.GP8,
    board.GP9,
    board.GP10,
    board.GP11,
    board.GP12,
    board.GP13,
    board.GP14,
)
# ダイオードの向きを指定
# COL2ROW: カソード(アノード側がスイッチ)がROW側に向いている
Nana.diode_orientation = DiodeOrientation.COL2ROW

# レイヤーモジュールの有効化
layers_ext = Layers()
Nana.modules.append(layers_ext)

# キーボード定義拡張 
Nana.extensions.append(MediaKeys())

# HoldTap を先頭に追加(時間監視処理優先の為)
holdtap = HoldTap()
Nana.modules = [holdtap] + Nana.modules  # 先頭へ追加

# OSからの要求 (Caps Lock / Num Lock等) を取得する拡張機能
Nana.lock_status = LockStatus()
Nana.extensions.append(Nana.lock_status)
# RGB extentionの設定
Nana.extensions.append(Nana.rgb)

# マウスモジュールを有効化
mouse_keys = MouseKeys()
Nana.modules.append(mouse_keys)
mouse = Mouse(usb_hid.devices)
cc = ConsumerControl(usb_hid.devices)  # 音量制御用

ast = AnalogStick()
is_dragging = False

# ホイール (GP18, GP19)
encoder = Wheel()

# --- Boost switch GPIO ピンの設定 (内部プルアップ) ---
boost_sw = digitalio.DigitalInOut(board.GP15)
boost_sw.direction = digitalio.Direction.INPUT
boost_sw.pull = digitalio.Pull.UP

# -------------------------------------------------------------------
# 2. カスタムキー
# -------------------------------------------------------------------
def _roya_on(key, kb, *args):
    kb.oya_pressed(2)
def _loya_on(key, kb, *args):
    kb.oya_pressed(1)
def _oya_off(key, kb, *args):
    kb.oya_released()

class JPkeys:
    def __init__(self):
        self.make_kana_keys()

    def jp_press(self, key, kb, *args):
        if kb.senkokey[1] is not None:
            kb.senkokey[0] = 0
            kb.push_kana9()
        kb.senkokey[1] = key.jp

    def make_kana_keys(self):
        global kanainfo
        for akey in kanainfo:
            key = make_key(names='jp0', on_press=self.jp_press)
            key.jp = akey[1:]
            setattr(self, akey[0], key)

def queue_keys(key_list):
    for key in key_list:
        Nana.keyQueue.append(key)

def _app1_on(*args, **kwargs):
    cc.send(0x0194)  # 0x0194: AL Local Machine Browser (マイコンピュータ / APP1)
def _app2_on(*args, **kwargs):
    cc.send(0x0192)  # 0x0192: AL Calculator (電卓 / APP2)
def _mcu_rst_on(*args, **kwargs):
    microcontroller.reset() # マイコンリセット関数
def _os_tgl_on(*args, **kwargs):
    Nana.OS_tggle()
def _ime_enadis_on(*args, **kwargs):
    Nana.toggle_kana_enable()
def _toggle_stick_on(*args, **kwargs):
    Nana.stick_md = not Nana.stick_md
    Nana.color_led()
def _henkan_on(*args, **kwargs):
    if Nana.os == 0:
        Nana.keyQueue.append(KC.HENK)
def _muhenkan_on(*args, **kwargs):
    if Nana.os == 0:
        Nana.keyQueue.append(KC.MHEN)
def _full_copy_on(*args, **kwargs):
    queue_keys([KC.LCTL(KC.A), KC.LCTL(KC.C), KC.END]) # 全コピー
def _sel_one_on(*args, **kwargs):
        queue_keys([KC.HONE, KC.HOME, KC.RSFT(KC.DOWN)]) # 一行選択
def _del_fw_on(*args, **kwargs):
    if Nana.sftkey:
        queue_keys([KC.RSFT(KC.HOME), KC.RSFT(KC.HOME), KC.DEL]) # 前方削除
def _del_bk_on(*args, **kwargs):
    if Nana.sftkey:
        queue_keys([KC.RSFT(KC.END), KC.DEL]) # 後方削除
def _dup_on(*args, **kwargs):
    queue_keys([KC.LCTL(KC.C), KC.LCTL(KC.V)])
def _indent_on(*args, **kwargs):
    queue_keys([KC.HOME, KC.TAB])
def _analog_calib(*args, **kwargs):
    ast.analog_calibration()
def _bra_back(*args, **kwargs):
    cc.send(0x0224)  # 0x0224: Browser Back
def _bra_foward(*args, **kwargs):
    cc.send(0x0225)  # 0x0225: Browser Foward

# Function handlers
Func_handlers = {
    'app1': _app1_on,
    'app2': _app2_on,
    'ripl': _mcu_rst_on,
    'ost': _os_tgl_on,
    'imsw': _ime_enadis_on,
    'stck': _toggle_stick_on,
    'henk': _henkan_on,
    'mhen': _muhenkan_on,
    'ctac': _full_copy_on,
    'sel1': _sel_one_on,
    'delf': _del_fw_on,
    'delb': _del_bk_on,
    'dup': _dup_on,
    'indt': _indent_on,
    'acal': _analog_calib,
    'maep': _bra_back,
    'atop': _bra_foward,
}

# Fucntion Keys
class FnKeys:
    def __init__(self):
        self.id = 'fnk'
        self.make_fnkeys()
        self.make_oyakeys()

    def make_fnkeys(self):
        global FuncKeys, Func_handlers
        for fname, hndl in Func_handlers.items():
            key = make_key(names=self.id, on_press=hndl)
            setattr(self, fname, key)
    
    def make_oyakeys(self):
        oyahan = {
            'roy': (_roya_on, _oya_off), 
            'loy': (_loya_on, _oya_off),
        }
        for fname, (onhand, offhand) in oyahan.items():
            key = make_key(names=self.id, on_press=onhand, on_release=offhand)
            setattr(self, fname, key)

jp = JPkeys()
fn = FnKeys()

# 独自キー Main keys
KC_CAPS = KC.RSFT(KC.CAPS) # caps lock Windows/chrome で処理を合わせる為
KC_SSPC = KC.LSFT(KC.SPC) # Shift付き
KC_SENT = KC.LSFT(KC.ENT)
KC_STAB = KC.LSFT(KC.TAB)
KC_CADL = KC.LCTL(KC.LALT(KC.DEL)) # Ctrl+Alt+Del
KC_CBRK = KC.LCTL(KC.PAUS) # Ctrl+Break
KC_CTLS = KC.LCTL(KC.S)
KC_CTLZ = KC.LCTL(KC.Z)
KC_CTLX = KC.LCTL(KC.X) # 一行削除
KC_CTLC = KC.LCTL(KC.C)
KC_CTLV = KC.LCTL(KC.V)
KC_CTLF = KC.LCTL(KC.F)
KC_CTLA = KC.LCTL(KC.A)
KC_CTLE = KC.LCTL(KC.E)
KC_CTLD = KC.LCTL(KC.D)
KC_CTLG = KC.LCTL(KC.G)

KC_FSFT = KC.LM(0, KC.RSFT)
KC_FCTL = KC.LM(0, KC.LCTL)
KC_FWIN = KC.LM(0, KC.LWIN)
KC_FNA = KC.MO(4)
KC_FNB = KC.LT(5, KC.SPC, tap_time=220)
KC_FNC = KC.MO(6)
KC_SFT3 = KC.LT(3, KC.SPC, tap_time=220)

KC_ICTL = KC.HT(fn.indt, KC_FCTL, tap_time=220)
KC_LBAL = KC.HT(KC.MB_LMB, KC.LALT, tap_time=220)
KC_LBNO = KC.HT(KC.MB_LMB, KC.NO, tap_time=220)

Nana.kana_on = [KC.LANG1, KC.HENK]
Nana.kana_off = [KC.LANG2, KC.MHEN]

AgentKeyinfo = { 
    ((0,2,3,5), ((12, KC.COLN),)),
    ((2,3,5), ((10, KC.PLUS),)),
    ((5,), ((44, KC.DQUO),(42, KC.TILD),(8, KC.PERC))),
}

# -------------------------------------------------------------------
# 4. 高速入力処理ループ
# -------------------------------------------------------------------
def process_controls():
    global is_dragging, boost_sw

    fast = boost_sw.value is False  # Boost SW on なら

    # --- A. ホイール（エンコーダー）の計算 ---
    diff = encoder.is_rotate()
    if diff != 0:
        if fast:
            diff *= 2   # 倍速
        # 右親 押下なら 音量制御
        if 3 in Nana.active_layers:
            if diff > 0:
                cc.send(ConsumerControlCode.VOLUME_INCREMENT) # 音量UP
            else:
                cc.send(ConsumerControlCode.VOLUME_DECREMENT) # 音量DOWN
        else:
        # 通常は縦スクロール
            mouse.move(wheel=diff)
        Nana.key_time = -1
    else:
    # --- B. アナログスティックの計算 ---
        moved, move_x, move_y = ast.get_move_value()

        if moved is True:
            if Nana.stick_md:
                if KC.MB_LMB in Nana.keys_pressed:
                    if not is_dragging:
                        mouse.press(1)  # 1: mouse LBTN
                        is_dragging = True
                elif is_dragging:
                    mouse.release(1) 
                    is_dragging = False

                # --- C. マウス操作の送信 ---
                if fast: # 逓倍
                    if abs(move_x) >= 2: move_x = int(move_x/2)
                    if abs(move_y) >= 2: move_y = int(move_y/2) 
                mouse.move(x=move_x, y=move_y)
            else:
                if abs(move_x) > 2:
                    key_to_tap = KC.RIGHT if move_x > 0 else KC.LEFT
                    Nana.tap_key(key_to_tap)
                    #time.sleep(0.06)
                if abs(move_y) > 2:
                    key_to_tap = KC.DOWN if move_y > 0 else KC.UP
                    Nana.tap_key(key_to_tap)
                    #time.sleep(0.06)
                Nana.key_time = -1

Nana.before_matrix_scan = process_controls

# -------------------------------------------------------------------
# 5. キーマップ
# -------------------------------------------------------------------
# キーマップの定義 (8行 × 7列 の例)
Nana.keymap = [
    # Layer 0: Base Layer
    [
        KC.ESC, KC.W,   KC.R,  KC.Y,  KC.I,   KC.P,   KC.NO,
        KC.TAB, KC.S,   KC.F,  KC.H,  KC.K,   KC.SCLN,KC.NO,
        KC_LBAL,KC.X,   KC.V,  KC.N,  KC.COMM,KC.SLSH,KC.MB_MMB,
        KC.NO,  KC.LWIN,KC_FNB,fn.roy,fn.atop,KC.NO,  KC.SPC,
        KC.NO,  fn.maep,fn.loy,KC_FNA,KC_FNC, KC.NO,  KC_SFT3,
        KC.Z,   KC.C,   KC.B,  KC.M,  KC.DOT, KC.ALT,KC.MB_LMB,
        KC.A,   KC.D,   KC.G,  KC.J,  KC.L,   KC.ENT, KC.MB_RMB,
        KC.Q,   KC.E,   KC.T,  KC.U,  KC.O,   KC.JYEN,fn.stck,
    ],

    # Layer 1: 日本語 Base Layer
    [
        KC.ESC, jp.c3,  jp.c5, jp.c7, jp.c9,  jp.cb,  KC.NO,
        KC.TAB, jp.b3,  jp.b5, jp.b7, jp.b9,  jp.bb,  KC.NO,
        KC_LBNO,jp.a3,  jp.a5, jp.a7, jp.a9,  jp.ab,  KC.TRNS,
        KC.NO,  KC_FWIN,KC_FNB,fn.roy,fn.atop,KC.NO,  KC_SSPC,
        KC.NO,  fn.maep,fn.loy,KC_FNA,KC_FNC, KC.NO,  KC_SFT3,
        jp.a2,  jp.a4,  jp.a6, jp.a8, jp.aa,  KC.NO,  KC.TRNS,
        jp.b2,  jp.b4,  jp.b6, jp.b8, jp.ba,  KC.ENT, KC.TRNS,
        jp.c2,  jp.c4,  jp.c6, jp.c8, jp.ca,  KC.JYEN,KC.TRNS,
    ],

    # Layer 2: Num Lock
    [
        KC.ESC, KC.QUOT,KC.LBRC,KC.ASTR,KC.N8, KC.NO,  KC.NO,
        KC.TAB, KC.CIRC,KC.LPRN,KC.MINS,KC.N5, KC.SCLN,KC.NO,
        KC.LALT,KC.AT,  KC.UNDS,KC.N0,  KC.N2, KC.SLSH,KC.TRNS,
        KC.NO,  KC.NO,  KC_FNB, fn.roy,KC.NO, KC.NO,   KC.SPC,
        KC.NO,  KC.NO,  fn.loy, KC_FNA, KC.DOT,KC.NO,  KC.SPC,
        KC.RO,  KC.PULS,KC.EQL, KC.N1,  KC.N3, KC.RALT,KC.TRNS,
        KC.GRV, KC.AMPR,KC.RPRN,KC.N4,  KC.N6, KC.ENT, KC.TRNS,
        KC.EXLM,KC.HASH,KC.RBRC,KC.N7,  KC.N9, KC.NO,  KC.TRNS,
    ],

    # Layer 3: Shift3 Layer
    [
        KC.ESC, KC.F2,  KC.F4,  KC.ASTR,KC.N8, KC.NO,  KC.NO,
        KC_STAB,KC.F6,  KC.F8,  KC.MINS,KC.N5, KC.SCLN,KC.NO,
        KC.LALT,KC.F12, KC.NO,  KC.N0,  KC.N2, KC.SLSH,KC.TRNS,
        KC.NO,  fn.ost, KC_SSPC,fn.roy, KC.NO, KC.NO,  KC_SSPC,
        KC.NO,  KC.NO,  fn.loy, KC.NO,  KC.DOT,KC.NO,  KC.TRNS,
        KC.F11, KC.NO,  KC.NO,  KC.N1,  KC.N3, KC.RALT,KC.TRNS,
        KC.F5,  KC.F7,  KC.F9,  KC.N4,  KC.N6, KC_SENT,KC.TRNS,
        KC.F1,  KC.F3,  KC.F10, KC.N7,  KC.N9, KC.NO,  KC.TRNS,
    ],
    
    # Layer 4: FnA Ctl & Move
    [
        KC.ESC, KC.NO,  KC.NO,  fn.sel1,KC.INS, fn.delf,KC.NO,
        KC_ICTL,KC_CTLS,KC_CTLF,fn.dup, KC.UP,  fn.delb,KC.NO,
        KC.LALT,KC_CTLX,KC_CTLV,KC.NO,  KC.DOWN,KC.NO,  KC.TRNS,
        KC.NO,  KC.NO,  KC_FSFT,fn.roy, KC.NO,  KC.NO,  KC_FSFT,
        KC.NO,  KC.NO,  fn.loy, KC.TRNS,KC.TG(2),KC.NO, KC.SPC,
        KC_CTLZ,KC_CTLC,KC.NO,  KC.LEFT,KC.RGHT,KC.RALT,KC.TRNS,
        KC_CTLA,KC_CTLD,KC_CTLG,KC.END, KC.PGDN,KC.DEL, KC.TRNS,
        KC.NO,  KC_CTLE,KC.NO,  KC.HOME,KC.PGUP,KC.BKSP,KC.TRNS,
    ],

    # Layer 5: RfB Num & kigo
    [
        KC_CTLZ,KC.RPRN,KC.LBRC,KC.ASTR,KC.N8, KC.NO,  KC.NO,
        KC_STAB,KC.CIRC,KC.PLUS,KC.MINS,KC.N5, KC.SCLN,KC.NO,
        KC.LALT,KC.AT,  KC.UNDS,KC.N0,  KC.N2, KC.SLSH,KC.TRNS,
        KC.NO,  KC_CAPS,KC.TRNS,fn.roy,  KC.NO, KC.NO,  KC.SPC,
        KC.NO,  KC.NO,  fn.loy, KC_FSFT,KC.DOT,KC.NO,  KC_FSFT,
        KC.RO,  KC.EXLM,KC.EQL, KC.N1,  KC.N3, KC.RALT,KC.TRNS,
        KC.GRV, KC.AMPR,KC.QUOT,KC.N4,  KC.N6, KC_SENT,KC.TRNS,
        KC.LPRN,KC.HASH,KC.RBRC,KC.N7,  KC.N9, KC.NO,  KC.TRNS,
    ],

    # Layer 6: RfC Layer
    [
        fn.ripl,KC.NO,  KC.NO,  fn.mhen,fn.app1,KC.NO,  KC.NO,
        KC.PSCR,KC.NO,  KC.NO, KC.LANG5,fn.app2,KC.NO,  KC.NO,
        KC.PAUS,KC.NO,  KC.NO,  KC.KANA,KC.MUTE,KC.NO,  KC.NO,
        KC.NO,  fn.imsw,KC.NO,  KC.NO,  KC.NO,  KC.NO,  KC.NO,
        KC.NO,  KC.NO,  KC.NO,  KC.NO,  KC.TRNS,KC.NO,  KC.NO,
        KC_CADL,fn.ctac,KC_CBRK,KC.LANG4,KC.NO, KC.SLCR,KC.NO,
        fn.acal,KC.NO,  KC.NO, KC.LANG3,KC.BRID,KC.NO,  KC.NO,
        KC.NO,  KC.NO,  KC.NO,fn.henk,KC.BRIU,KC.RELOAD,KC.NO,
    ]
]

if __name__ == '__main__':
    Nana.go()