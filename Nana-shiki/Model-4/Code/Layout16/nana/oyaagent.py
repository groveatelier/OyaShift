# OyaAgent 2027/1/1

from kmk.keys import KC
from nana.nanakeys import JPkeys
from nana.layer7 import HTLayers

class CommonInfo:
    def __init__(self):
        self.layer_num = 128
        self.keyin7 = [0, None]
        self.sftkey = False
        self.layers = None

# OyaAgent クラス
class OyaAgent():
    def __init__(self, 
        comi,
        jp_layer = 1,
        handak = (14,40), # for 半濁key
    ) -> None:
        self.comi = comi
        self.used9 = []
        self.agent_info = {}
        #self.agentBuf = []
        self.slidctl = 0
        self.sft_key = None
        self.fn_key = None
        self.kana_tm = None
        self.handak_coord = handak
        self.jp_layer = jp_layer
        self.sftsend = 0
        self.handak = False
        self.keyQueue = []
        self.ime_mode = 0
        self.altkey = False
        self.ok_status = [-1,None]
    
    def search_free(self, layer, int_coord):
        agent_key = None
        shifted = False 
        for info in self.agent_info:
            if layer in info[0]:
                for ags in info[1]:
                    if int_coord == ags[0]:
                        agent_key = ags[1]
                        shifted = ags[2]
                        self.used9.append([int_coord, agent_key, shifted])
                        break
        return agent_key, shifted
    
    def search_busy(self, int_coord):
        agent_key = None
        shifted = False
        if len(self.used9) > 0:
            for info in self.used9:
                if int_coord == info[0]:
                    agent_key = info[1]
                    shifted = info[2]
                    self.used9.remove(info)
                    break
        return agent_key, shifted
    
    def oya_shift_timeout(self, index):
        self.ok_status[1] = None

    # 親指キー操作確認
    def oya_operate(self, keyb, key, is_press, int_coord):
        if int_coord in self.sft_key[0]:    # 親指シフトキー
            index = 0 if int_coord == self.sft_key[0][0] else 1
            self.comi.sftkey = True if is_press else False
            if is_press:
                self.comi.keyin7[0] = index+1
                if self.comi.keyin7[1] is not None and self.kana_tm is not None:
                    keyb.cancel_timeout(self.kana_tm)
                    self.kana_tm = None
                    self.push_kana9()
                    return True
                #sft_cand = self.sft_key[1][index]
                if self.ok_status == [-1, None]: # 新規親キー
                    timerkey = keyb.set_timeout( 300, lambda: self.oya_shift_timeout(index) )
                    self.ok_status = [index, timerkey]
                    #self.agentBuf.append([sft_cand,int_coord])
                elif self.ok_status[1] is not None: # 時間内に再度の親キー
                    keyb.cancel_timeout(self.ok_status[1]) 
                    self.ok_status[1] = None
                    if index == 0:
                        self.ime_mode = 2   # IME off
                    elif self.ok_status[0] == 0:
                        self.ime_mode = 1   # IME on
                    elif self.comi.layer_num == 1:
                        # 右親ダブル shift0
                        keyb.resume_process_key(self, self.sft_key[2], is_press, None)
                        self.sftsend += 1
                        self.ok_status[0] = index
                        return True

                    self.ok_status[0] = index
                    #self.agentBuf.append([sft_cand,int_coord])
            else:
                self.comi.keyin7[0] = 0    # 親shift release
                if index == self.ok_status[0]:  # 押されたキーが同じなら消しておく
                    self.ok_status[0] = -1
                if self.sftsend > 0:
                    # Shift pressed を送付済なら release を送付
                    keyb.resume_process_key(self, self.sft_key[1][index], is_press, None)
                    self.sftsend -= 1
                    if self.comi.layer_num == 0:    # 0なら削除トライ
                        self.comi.layers.deactivate_layer(keyb,0)
                    return True
                #if len(self.agentBuf) > 0:
                #    self.agentBuf.pop(0)
            return False
        else:
            if int_coord in self.handak_coord:
              self.altkey = True if is_press else False # 半濁音フラグ
        return False

    # FnA/B キー操作確認
    def fnab_operation(self, keyb, is_press, int_coord):
        ctl_drift = False
        if int_coord in self.fn_key[0]:
            fninx = 0 if int_coord == self.fn_key[0][0] else 1
            if self.ok_status[1] is not None and is_press and fninx == self.ok_status[0]:
                # Ctl流し確定 
                keyb.cancel_timeout( self.ok_status[1] )
                self.ok_status[1] = None
                slid_ctl = self.fn_key[1][fninx]
                #self.agentBuf = []
                self.comi.keyin7[0] = 0
                self.slidctl += 1
                keyb.resume_process_key(self, slid_ctl, is_press, None)    # CTL0
                ctl_drift = True
            elif not is_press and self.slidctl > 0:
                # Ctl流し終了
                slid_ctl = self.fn_key[1][fninx]
                self.slidctl -= 1
                keyb.resume_process_key(self, slid_ctl, is_press, None)
                ctl_drift = True
        return ctl_drift                

    # かな出力操作
    def kana_operation(self, keyb, key, is_press, int_coord):
        if hasattr(key, 'jp'):    # かなキー判断
            if self.kana_tm is not None:
                keyb.cancel_timeout(self.kana_tm)   # clear Timer
                self.kana_tm = None
            if is_press:
                if self.comi.keyin7[1] is None: # 1st key
                    self.push_kana9()   # 重なり吐き出し
                    self.comi.keyin7[1] = key.jp
                    self.kana_tm = keyb.set_timeout(300, lambda: self.push_kana9())
                else:
                    self.push_kana9()   # かな確定
                return True
            else:
                self.push_kana9()   # 単独があれは吐き出し
        return False

    def push_kana9(self):
        if self.comi.keyin7[1] is None:
            return
        moji = self.comi.keyin7[1][self.comi.keyin7[0]]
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
        self.comi.keyin7[1] = None

    def process_key(self, keyb, key, is_pressed, int_coord):
        if int_coord != None:
            # fnA/B 確認
            if self.fnab_operation(keyb, is_pressed, int_coord):
                return None
            # かな出力確認
            if self.kana_operation(keyb, key, is_pressed, int_coord):
                return None
            # OyaKey確認
            if self.oya_operate(keyb, key, is_pressed, int_coord):
                return None

            if is_pressed:
                if self.ok_status[0] >= 0:
                    agent, shifted = self.search_free(self.comi.layer_num, int_coord)
                    if agent is not None:
                        if shifted:
                            key = agent
                        else:
                            for shiftkey in self.sft_key[1]:
                                if shiftkey in keyb.keys_pressed:
                                    keyb.resume_process_key(self, shiftkey, False, None) # シフトキー解除
                            keyb.resume_process_key(self, agent, is_pressed, None)  # Agent key
                            key = None
            else:
                agent, shifted = self.search_busy(int_coord)
                if agent is not None:
                    if shifted:
                        key = agent
                    else:
                        keyb.resume_process_key(self, agent, is_pressed, None)  # Agent key
                        if self.ok_status[0] >= 0:
                            shiftkey = self.sft_key[1][self.ok_status[0]]
                            keyb.resume_process_key(self, shiftkey, True, None) # シフトキー再ON
                        key = None
        return key

    # Shift 後の本命キー吐き出し
    def after_hid_send(self, nana):
        # 処理間引き 4
        if nana.cycle_count & 3 != 0:
            return

        # Key Queue吐き出し
        if len(self.keyQueue) > 0:
            nana.tap_key(self.keyQueue[0])
            self.keyQueue.pop(0)

        # IME mode 設定
        if self.ime_mode:
            nana.kana_mode_sw(self.ime_mode == 1)
            self.ime_mode = 0
