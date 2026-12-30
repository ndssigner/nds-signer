/* What arm7/src/aptina.c needs of libnds, for test_aptina.c */
#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef uint8_t u8;
typedef uint16_t u16;
typedef uint32_t u32;
enum { I2cDev_MCU, McuReg_CamLed };
static inline void i2cLock(void) {}
static inline void i2cUnlock(void) {}
static inline void i2cWriteRegister8(int dev, int reg, int value)
{
	(void)dev; (void)reg; (void)value;
}
void threadWaitForVBlank(void);
