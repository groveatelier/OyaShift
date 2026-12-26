
from kmk.keys import KC, make_key

# かな情報
kanainfo = [
    ['c2','.DOT','xa','.QUES'],['c3','ka','e','ga'],['c4','ta','ri','da'],['c5','ko','xya','go'],['c6','sa','re','za'],
    ['c7','ra','pa','yo'],['c8','ti','di','ni'],['c9','ku','gu','ru'],['ca','tu','du','ma'],['cb','.COMM','pi','xe'],
    ['b2','u','wo','vu'],['b3','si','a','zi'],['b4','te','na','de'],['b5','ke','xyu','ge'],['b6','se','mo','ze'],
    ['b7','ha','ba','mi'],['b8','to','do','o'],['b9','ki','gi','no'],['ba','i','po','xyo'],['bb','nn','.LABK','xtu'],
    ['a2','.DOT','xu','kigou'],['a3','hi','.MINS','bi'],['a4','su','ro','zu'],['a5','hu','ya','bu'],['a6','he','xi','be'],
    ['a7','me','pu','nu'],['a8','so','zo','yu'],['a9','ne','pe','mu'],['aa','ho','bo','wa'],['ab','.SLSH','.RABK','xo'],
]

class JPkeys:
    def __init__(self, agent):
        self.agent = agent
        self.make_kana_keys()

    def jp_press(self, key, kb, *args):
        if self.agent.keyin7[1] is not None:
            self.agent.keyin7[0] = 0
            self.agent.push_kana9()
        self.agent.keyin7[1] = key.jp

    def make_kana_keys(self):
        global kanainfo
        for akey in kanainfo:
            key = make_key(names='jp0', on_press=self.jp_press)
            key.jp = akey[1:]
            setattr(self, akey[0], key)

# OyaAgent クラス
class OyaAgent():
    def __init__(self, 
        nana, # for resume_process_key handler
        sft_key, # ((30,24),(KC.LSFT,KC.RSFT))
        jp_layer = 1,
        handak = (14,40), # for 半濁key
        ignore = (23,31,34) # for Layer key
    ) -> None:
        self.used9 = []
        self.agent_info = {}
        self.agentBuf = []
        self.nana = nana
        self.sft_key = sft_key
        self.handak_coord = handak
        self.ig_coord = ignore
        self.jp_layer = jp_layer
        self.keyin7 = [0, None]
        self.oyashift = False
        self.handak = False
        self.sfthold = False
        self.keyQueue = []
        self.ime_mode = 0
        self.sftkey = False
        self.altkey = False
    
    def search_agent(self, info, key):
        agent_key = None
        for ags in info:
            if key == ags[0]:
                agent_key = ags[1]
                return agent_key
        return None

    def search_free(self, layer, int_coord):
        agent_key = None
        for info in self.agent_info:
            if layer in info[0]:
                agent_key = self.search_agent(info[1],int_coord)
                if agent_key is not None:
                    self.used9.append(int_coord)
                    break
        return agent_key
    
    def search_busy(self, int_coord):
        if int_coord in self.used9:
            for info in self.agent_info:
                agent_key = self.search_agent(info[1],int_coord)
                if agent_key is not None:
                    self.used9.remove(int_coord)
                    break
            return agent_key
        return None

    def set_moassi(self, keyb, is_press, int_coord):
        is_hit = False
        if int_coord in self.sft_key[0]:
            is_hit = True
            self.sftkey = True if is_press else False
        else:
            if int_coord in self.handak_coord:
              self.altkey = True if is_press else False
            if not is_press and int_coord != None:
                self.ime_mode = 0
                keyb.gc_exec = False
        return is_hit

    def push_kana9(self):
        moji = self.keyin7[1][self.keyin7[0]]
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
        self.keyin7[1] = None

    def oya_pressed(self, oyaid):
        index = 1 if oyaid == self.sft_key[0][0] else 2
        self.keyin7[0] = index
        if self.keyin7[1] is not None:
            self.push_kana9()
        if self.ime_mode == 1 and index == 2:
            self.ime_mode = 256
        elif index == 1 and self.ime_mode:
            self.ime_mode = 128
        else:
            self.ime_mode = index
        self.nana.spend_time = 0

    def pre_process_key(self, keyb, key, is_pressed, int_coord):
        if self.set_moassi(keyb, is_pressed, int_coord):
            agentshift = self.sft_key[1][0] if int_coord == self.sft_key[0][0] else self.sft_key[1][1]
            if is_pressed:
                self.oya_pressed(int_coord)
                if keyb.prev_layer != self.jp_layer:
                    self.agentBuf.append([agentshift,int_coord])
                return None
            else:
                self.keyin7[0] = 0 # 親シフト解除
                if self.sfthold:
                    key = agentshift
                    self.sfthold = False
                elif len(self.agentBuf) > 0:
                    self.agentBuf = []
        if int_coord != None and keyb.prev_layer != self.jp_layer and int_coord not in self.ig_coord:
            if is_pressed:
                if len(self.agentBuf) > 0:
                    agent = self.search_free(keyb.prev_layer, int_coord)
                    if agent is not None:
                        key = agent # 代わりがあれば置き換え
                    else:
                        self.agentBuf.append([key,int_coord]) # 今のキーを9
                        key, int_coord = self.agentBuf.pop(0) # 9されたシフトに書き換え
                        self.sfthold = True
            else:
                agent = self.search_busy(int_coord)
                if agent is not None:
                    key = agent
        return key

    # Shift 後の本命キー吐き出し
    def after_hid_send(self, nana):
        if self.sfthold and len(self.agentBuf) > 0:
            nana.reprocess_key(self.agentBuf[0][0],self.agentBuf[0][1])
            self.agentBuf.pop(0)
        
        # 処理間引き 4
        if nana.cycle_count & 3 != 0:
            return

        # かな出力
        if self.keyin7[1] is not None and nana.spend_time > .08: # 80ms以上
            self.push_kana9()
        # Key Queue吐き出し
        if len(self.keyQueue) > 0:
            nana.tap_key(self.keyQueue[0])
            self.keyQueue.pop(0)

        # IME mode 設定
        def set_ime_mode(onoff):
            nana.kana_mode_sw(onoff)
            self.ime_mode = 0
        if self.ime_mode != 0:
            if self.ime_mode == 256 and nana.spend_time > 0.2:
                set_ime_mode(True)
            elif self.ime_mode == 128:
                set_ime_mode(False)
            elif nana.spend_time > 0.5:
                self.ime_mode = 0
