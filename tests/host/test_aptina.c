/* Host test for arm7/src/aptina.c: starting the camera again must not wait
 * for a command the sensor does not take. The fake sensor does what a real
 * DSi XL was seen to do: it stays in its capture state through standby, and
 * a capture command given in that state is left pending. */
#include <nds.h>
#include <stdio.h>

#include "aptina.h"
#include "aptina_i2c.h"

enum { STATE_PREVIEW = 3, STATE_CAPTURE = 7 };

static struct sensor { u16 mcuAddress, state, cmd; bool standby; } s_sensors[2];
static int s_vblanks;

static struct sensor *sensor(u8 device) { return &s_sensors[device == I2C_CAM_OUTER]; }

static void step(struct sensor *s)
{
	if (s->cmd == CAPTURE_MODE_CAPTURE && s->state != STATE_CAPTURE) {
		s->state = STATE_CAPTURE;
		s->cmd = 0;
	} else if (s->cmd == CAPTURE_MODE_PREVIEW) {
		s->state = STATE_PREVIEW;
		s->cmd = 0;
	}
}

void threadWaitForVBlank(void)
{
	s_vblanks++;
	step(&s_sensors[0]);
	step(&s_sensors[1]);
}

bool aptWriteRegister(u8 device, u16 reg, u16 data)
{
	struct sensor *s = sensor(device);
	if (reg == 0x098C)
		s->mcuAddress = data;
	else if (reg == 0x0990 && s->mcuAddress == 0xA103)
		s->cmd = data;
	else if (reg == 0x0018)
		s->standby = data & 1;
	return true;
}

u16 aptReadRegister(u8 device, u16 reg)
{
	struct sensor *s = sensor(device);
	switch (reg) {
	case 0x0018: return s->standby ? 0x4001 : 0;
	case 0x301A: return s->standby ? 0 : 0x0004;
	case 0x0990:
		return s->mcuAddress == 0xA103 ? s->cmd : s->mcuAddress == 0xA104 ? s->state : 0;
	default:     return 0;
	}
}

static int s_fail;
static void start(const char *what, u8 device)
{
	s_vblanks = 0;
	bool ok = aptActivate(device) && aptSetMode(CAPTURE_MODE_CAPTURE);
	ok = ok && sensor(device)->state == STATE_CAPTURE && s_vblanks < 30;
	printf("%s %s: %d frames\n", ok ? "ok  " : "FAIL", what, s_vblanks);
	if (!ok)
		s_fail = 1;
}

int main(void)
{
	s_sensors[0].state = s_sensors[1].state = STATE_PREVIEW;
	start("outer camera, first scan", I2C_CAM_OUTER);
	aptDeactivate(I2C_CAM_OUTER);
	start("outer camera, second scan", I2C_CAM_OUTER);
	start("outer camera, mode sent again while streaming", I2C_CAM_OUTER);
	aptDeactivate(I2C_CAM_OUTER);
	start("inner camera, first scan", I2C_CAM_INNER);
	aptSetMode(CAPTURE_MODE_PREVIEW);
	start("inner camera, back from preview", I2C_CAM_INNER);
	return s_fail;
}
