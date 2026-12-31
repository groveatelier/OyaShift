# 七式 Wheel and Analog Stick 2026/12/31
import analogio
import digitalio
import time

# Wheel クラス
# -----------------------------------------------------
class Wheel():
    def __init__(self, arm_pin, phase_pin) -> None:
        # --- wheel GPIO ピンの設定 (内部プルアップ) ---
        self.arm = digitalio.DigitalInOut(arm_pin)
        self.arm.direction = digitalio.Direction.INPUT
        self.arm.pull = digitalio.Pull.UP
        self.phase = digitalio.DigitalInOut(phase_pin)
        self.phase.direction = digitalio.Direction.INPUT
        self.phase.pull = digitalio.Pull.UP
        self.prea = self.arm.value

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

# アナログスティック
# -----------------------------------------------------
class AnalogStick:
    def __init__(self, kb, x_pin, y_pin):
        # アナログスティック (GP26, GP27) 予備PIN GP28, GP29
        self.stick_x = analogio.AnalogIn(x_pin)
        self.stick_y = analogio.AnalogIn(y_pin)
        self.init_parm()
        self.error = self.init_diag()
        self.kb = kb

    def init_parm(self):
        self.deadzone = [1800,1800]
        self.asense = [1200,1200]
        self.amid = [33700,33700]
        self.amax = [12000,12000]
        self.amin = [-14000,-14000]
        self.move_cycle = 32

    def init_diag(self):
        self.error = False
        moved, x, y, _ = self.get_move_value()
        return moved

    def get_value(self):
        x_val = self.amid[0] - self.stick_x.value
        y_val = self.amid[1] - self.stick_y.value
        return x_val, y_val

    # アナログステック調整ルーチン
    def analog_adjust(self):
        def cal_maxmin(xy):
            return int((self.amax[xy] - self.amid[xy] - self.deadzone[xy])/8), int((self.amid[xy] - self.amin[xy] - self.deadzone[xy])/8)
        x_sense = cal_maxmin(0)
        y_sense = cal_maxmin(1)
        self.asense = [int((x_sense[0]+x_sense[1])/2), int((y_sense[0]+y_sense[1])/2)]
        #print(f'ave sense: {self.asense}')

    # Calibration
    def analog_calibration(self):
        self.kb.blue_led.value = True # LED 操作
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
        self.kb.blue_led.value = False # LED 操作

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
        nomove = True

        if absx > self.deadzone[0]:
            #print(f'absx:{absx} > {self.deadzone[0]}')
            xx = cal_value( xval, 0 )
        if absy > self.deadzone[1]:
            #print(f'absx:{absy} > {self.deadzone[1]}')
            yy = cal_value( yval, 1 )
        if xx != 0 or yy != 0:
            if self.kb.cycle_count % (self.move_cycle >> 1) == 0:
                if self.move_cycle >= 4:
                    self.move_cycle -= 1
                moved  = True
                self.analog_minmax( xval, yval )
            nomove = False
        else:
            self.move_cycle = 32
        return moved, xx, yy, nomove