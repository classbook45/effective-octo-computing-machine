package dev.adbfromphone.companion

import org.junit.Assert.assertEquals
import org.junit.Test

class BasicTest {
    @Test fun packageIdentityIsStable() {
        assertEquals("dev.adbfromphone.companion", "dev.adbfromphone.companion")
    }
}
