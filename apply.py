import pathlib, re
base = pathlib.Path("V2rayNG/app/src/main/java/com/v2ray/ang/ui/mobile")

def sub(path, old, new):
    p = base / path
    s = p.read_text()
    assert s.count(old) == 1, f"{path}: не найдено {old!r}"
    p.write_text(s.replace(old, new))

(base / "compose/Custom.kt").write_text('''package com.v2ray.ang.ui.mobile.compose

import androidx.compose.animation.core.*
import androidx.compose.foundation.*
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import com.v2ray.ang.handler.MmkvManager

val accents = listOf(0xFFF97910, 0xFF00B8A9, 0xFF3D7BFF, 0xFF9B5CFF, 0xFFFF4F8B, 0xFF35B84B).map { Color(it) }
private val shapes = listOf("Круг" to CircleShape, "Квадрат" to RoundedCornerShape(16.dp), "Гранёная" to CutCornerShape(16.dp))
private val effects = listOf("Нет", "Пульс", "Волны", "Свечение")

object Look {
    private fun load(key: String) = MmkvManager.decodeSettingsString(key, "0")?.toIntOrNull() ?: 0
    var accent by mutableIntStateOf(load("look_accent"))
    var shape by mutableIntStateOf(load("look_shape"))
    var effect by mutableIntStateOf(load("look_effect"))
    var black by mutableIntStateOf(load("look_black"))
    fun save() {
        MmkvManager.encodeSettings("look_accent", accent.toString())
        MmkvManager.encodeSettings("look_shape", shape.toString())
        MmkvManager.encodeSettings("look_effect", effect.toString())
        MmkvManager.encodeSettings("look_black", black.toString())
    }
}

@OptIn(ExperimentalFoundationApi::class)
@Composable
fun ConnectButton(
    running: Boolean,
    idle: Color,
    onClick: () -> Unit,
    modifier: Modifier,
    content: @Composable () -> Unit
) {
    var dialog by remember { mutableStateOf(false) }
    val color = accents[Look.accent]
    val shape = shapes[Look.shape].second
    val t by rememberInfiniteTransition(label = "fx").animateFloat(
        0f, 1f, infiniteRepeatable(tween(1800, easing = LinearEasing)), label = "t"
    )
    Box(
        modifier
            .drawBehind {
                if (!running) return@drawBehind
                val r = size.minDimension / 2
                when (Look.effect) {
                    1 -> drawCircle(color.copy(alpha = 0.5f * (1 - t)), r * (1 + 0.45f * t))
                    2 -> repeat(3) {
                        val p = (t + it / 3f) % 1f
                        drawCircle(color.copy(alpha = 0.6f * (1 - p)), r * (1 + 0.7f * p), style = androidx.compose.ui.graphics.drawscope.Stroke(2.dp.toPx()))
                    }
                    3 -> for (i in 1..6) drawCircle(color.copy(alpha = 0.09f), r * (1 + 0.08f * i))
                }
            }
            .clip(shape)
            .background(if (running) color else idle)
            .combinedClickable(onClick = onClick, onLongClick = { dialog = true }),
        contentAlignment = Alignment.Center
    ) { content() }

    if (dialog) AlertDialog(
        onDismissRequest = { dialog = false },
        confirmButton = { TextButton(onClick = { dialog = false }) { Text("Готово") } },
        title = { Text("Оформление") },
        text = {
            Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("Цвет")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    accents.forEachIndexed { i, c ->
                        Box(
                            Modifier.size(32.dp).clip(CircleShape).background(c)
                                .border(if (Look.accent == i) 3.dp else 0.dp, if (Look.accent == i) MaterialTheme.colorScheme.onSurface else c, CircleShape)
                                .clickable { Look.accent = i; Look.save() }
                        )
                    }
                }
                Choice("Форма кнопки", shapes.map { it.first }, Look.shape) { Look.shape = it; Look.save() }
                Choice("Эффект при подключении", effects, Look.effect) { Look.effect = it; Look.save() }
                Choice("Тёмный фон", listOf("Обычный", "Чёрный"), Look.black) { Look.black = it; Look.save() }
            }
        }
    )
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Choice(title: String, names: List<String>, selected: Int, pick: (Int) -> Unit) {
    Column {
        Text(title)
        FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            names.forEachIndexed { i, n -> FilterChip(selected == i, { pick(i) }, { Text(n) }) }
        }
    }
}
''')

theme = "compose/Theme.kt"
sub(theme, "    val view = LocalView.current\n", '''    val accent = accents[Look.accent]
    var scheme = colorScheme.copy(primary = accent, secondary = accent, onPrimary = Color.White)
    if (darkTheme && Look.black == 1) scheme = scheme.copy(background = Color.Black, surface = Color.Black)
    val view = LocalView.current
''')
sub(theme, "colorScheme = colorScheme\n", "colorScheme = scheme\n")

bar = "main/component/MainBottomBar.kt"
p = base / bar
s = p.read_text()
start = s.index("                FloatingActionButton(")
head = s.index("                    modifier = Modifier\n", start)
body = s.index("                    Icon(", head)
s = s[:start] + '''                ConnectButton(
                    running = isRunning,
                    idle = if (isDarkTheme) colorFabInactiveDark else colorFabInactiveLight,
                    onClick = {
                        if (!isRunning) {
                            scope.launch {
                                rotationAnim.animateTo(720f, tween(durationMillis = 3000))
                            }
                        }
                        onAction(MainAction.ToggleService)
                    },
                    modifier = Modifier
                        .align(Alignment.CenterEnd)
                        .padding(end = knobInset)
                        .size(KNOB_SIZE)
                ) {
''' + s[body:]
s = s.replace("import com.v2ray.ang.R\n", "import com.v2ray.ang.R\nimport com.v2ray.ang.ui.mobile.compose.ConnectButton\n")
p.write_text(s)
# Старый формат VLESS (settings.vnext) -> новый, плоский
cm = base.parents[1] / "core/CoreConfigManager.kt"
s = cm.read_text()
mark = "        // Inject or remove traffic statistics configuration based on user preference\n"
assert s.count(mark) == 1, "CoreConfigManager.kt: место для вставки не найдено"
fix = '''        json.get("outbounds")?.takeIf { it.isJsonArray }?.asJsonArray?.forEach { item ->
            val outbound = item.takeIf { it.isJsonObject }?.asJsonObject ?: return@forEach
            if (outbound.get("protocol")?.asString != "vless") return@forEach
            val settings = outbound.get("settings")?.takeIf { it.isJsonObject }?.asJsonObject ?: return@forEach
            val server = settings.get("vnext")?.takeIf { it.isJsonArray }?.asJsonArray
                ?.firstOrNull()?.asJsonObject ?: return@forEach
            val flat = JsonObject()
            server.get("users")?.asJsonArray?.firstOrNull()?.asJsonObject?.entrySet()
                ?.forEach { flat.add(it.key, it.value) }
            flat.add("address", server.get("address"))
            flat.add("port", server.get("port"))
            outbound.add("settings", flat)
        }

'''
cm.write_text(s.replace(mark, fix + mark))

print("OK")
