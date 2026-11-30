package dev.adbfromphone.companion

import android.app.Activity
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.hardware.usb.UsbManager
import android.os.Build
import android.os.Bundle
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
    var lastEvent by remember { mutableStateOf("Waiting for USB attach/detach events.") }
    val devices = remember(refresh) { manager.deviceList.values.toList() }

    DisposableEffect(activity) {
        val filter = IntentFilter().apply {
            addAction(UsbManager.ACTION_USB_DEVICE_ATTACHED)
            addAction(UsbManager.ACTION_USB_DEVICE_DETACHED)
        }
        val receiver = object : BroadcastReceiver() {
            override fun onReceive(context: Context?, intent: Intent?) {
                lastEvent = when (intent?.action) {
                    UsbManager.ACTION_USB_DEVICE_ATTACHED -> "USB peripheral attached. THE CABLE HAS ENTERED THE CHAT."
                    UsbManager.ACTION_USB_DEVICE_DETACHED -> "USB peripheral detached. BRO LEFT THE SERVER."
                    else -> "Unknown USB event."
                }
                refresh++
            }
        }
        if (Build.VERSION.SDK_INT >= 33) {
            activity.registerReceiver(receiver, filter, Context.RECEIVER_NOT_EXPORTED)
        } else {
            @Suppress("DEPRECATION")
            activity.registerReceiver(receiver, filter)
        }
        onDispose { activity.unregisterReceiver(receiver) }
    }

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
                    Text(lastEvent, style = MaterialTheme.typography.bodyMedium)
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
