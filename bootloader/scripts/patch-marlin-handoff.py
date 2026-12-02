from pathlib import Path
p=Path('Tools/AP_Bootloader/bl_protocol.cpp')
s=p.read_text()
if 'SMARTPRINTCORE_MARLIN_HANDOFF' not in s:
 marker='    /*\n     * We hold back the programming of the lead words'
 check="""#if defined(SMARTPRINTCORE_MARLIN_HANDOFF)
    // Reject erased data and stale instruction words before disturbing USB.
    const uint32_t sp = app_base[0], pc = app_base[1];
    const bool stack_ok = !(sp & 7U) && (
        (sp > 0x20000000U && sp <= 0x20020000U) ||
        (sp > 0x24000000U && sp <= 0x24050000U) ||
        (sp > 0x30000000U && sp <= 0x30008000U) ||
        (sp > 0x38000000U && sp <= 0x38004000U));
    if (!stack_ok || !(pc & 1U) || pc < APP_START_ADDRESS ||
        pc >= APP_START_ADDRESS + board_info.fw_size) {
        return;
    }
#endif

"""
 assert marker in s
 s=s.replace(marker,check+marker)
 marker='    // we set sp as well as msp to avoid an issue with loading NuttX'
 cleanup="""#if defined(SMARTPRINTCORE_MARLIN_HANDOFF)
    // All device IRQ sources were disabled by port_disable(). Clear pending
    // state and the RTOS masks so Arduino HAL's SysTick can start normally.
    __disable_irq();
    SysTick->CTRL = 0;
    SysTick->LOAD = 0;
    SysTick->VAL = 0;
    for (unsigned i = 0; i < 8; ++i) {
        NVIC->ICER[i] = 0xffffffffU;
        NVIC->ICPR[i] = 0xffffffffU;
    }
    SCB->ICSR = SCB_ICSR_PENDSTCLR_Msk | SCB_ICSR_PENDSVCLR_Msk;
    MPU->CTRL = 0;
    __DSB();
    __ISB();
    asm volatile(
        "movs r2, #0\\n"
        "msr control, r2\\n"
        "isb\\n"
        "msr msp, %0\\n"
        "msr basepri, r2\\n"
        "msr faultmask, r2\\n"
        "msr primask, r2\\n"
        "bx %1\\n"
        : : "r"(stacktop), "r"(entrypoint) : "r2", "memory");
    __builtin_unreachable();
#endif

"""
 assert marker in s
 s=s.replace(marker,cleanup+marker)
 p.write_text(s)
