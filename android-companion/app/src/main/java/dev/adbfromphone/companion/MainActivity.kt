package dev.adbfromphone.companion

import android.app.Activity
import android.os.Bundle
import android.hardware.usb.UsbManager
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { CompanionScreen(this) }
    }
}

@Composable
private fun CompanionScreen(activity: Activity) {
    val manager = remember { activity.getSystemService(UsbManager::class.java) }
    var refresh by remember { mutableIntStateOf(0) }
    val devices = remember(refresh) { manager.deviceList.values.toList() }
    MaterialTheme(colorScheme = darkColorScheme()) {
        Scaffold { padding ->
            LazyColumn(
                modifier = Modifier.fillMaxSize().padding(padding).padding(20.dp),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                item {
                    Text("ADB FROM PHONE 💀", style = MaterialTheme.typography.headlineMedium)
                    Text("THE ANDROID SIDE HAS SPAWNED.", color = MaterialTheme.colorScheme.primary)
                    Text("USB host peripherals detected: ${devices.size}")
                    Button(onClick = { refresh++ }) { Text("Refresh USB inventory") }
                    Text("This lists peripherals hosted by THIS Android device. It does not prove an iPad connection or ADB authorization.")
                }
                if (devices.isEmpty()) {
                    item { Text("No USB host peripherals detected. THE CABLE HAS NOT ENTERED THE CHAT.") }
                } else {
                    items(devices) { device ->
                        ElevatedCard {
                            Column(Modifier.padding(12.dp)) {
                                Text(device.deviceName, style = MaterialTheme.typography.titleMedium)
                                Text("Vendor ID: ${device.vendorId} · Product ID: ${device.productId}")
                                Text("Interfaces: ${device.interfaceCount} · Class: ${device.deviceClass}")
                            }
                        }
                    }
                }
            }
        }
    }
}
