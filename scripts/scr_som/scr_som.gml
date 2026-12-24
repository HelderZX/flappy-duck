// Progresso guardado e sons.

function fd_load() {
	global.save = { v: 2, record: 0, coins: 0, skin: 0, owned: [true], sound: true };
	if (global.lcg != 0 || !file_exists("save.json")) return;
	try {
		var file = file_text_open_read("save.json");
		var old = json_parse(file_text_read_string(file));
		file_text_close(file);
		if (is_numeric(old[$ "record"])) SV.record = old.record;
		if (is_numeric(old[$ "coins"])) SV.coins = old.coins;
		if (is_array(old[$ "owned"])) SV.owned = old.owned;
		var skin = is_numeric(old[$ "skin"]) ? old.skin : 0;
		if (!is_numeric(old[$ "v"])) {
			// Progresso de quando havia mais quatro patos, do lugar 7 ao 10: saem da lista e o que custaram volta em moedas
			var paid = [200, 300, 500, 600];
			for (var i = 0; i < 4 && array_length(SV.owned) > 7; i++) {
				if (SV.owned[7] == true) SV.coins = min(MAX_COINS, SV.coins + paid[i]);
				array_delete(SV.owned, 7, 1);
			}
			skin = skin > 10 ? skin - 4 : (skin >= 7 ? 0 : skin);
		}
		if (skin < array_length(global.ducks)) SV.skin = skin;
		if (is_bool(old[$ "sound"])) SV.sound = old.sound;
	} catch (problem) {
		// com o ficheiro estragado começa-se do zero
	}
}

function fd_store() {
	if (global.lcg != 0) return; // os testes não mexem no progresso
	var file = file_text_open_write("save.json");
	file_text_write_string(file, json_stringify(SV));
	file_text_close(file);
}

// Os sons são notas simples, feitas aqui em vez de virem de ficheiros.
// Cada nota: frequência inicial e final, duração, onda (0 quadrada, 1 triângulo, 2 serra), volume e atraso.
function fd_sounds_init() {
	global.snd = {};
	fd_sound_add("flap", [[320, 560, 0.09, 1, 0.16, 0]]);
	fd_sound_add("point", [[660, 700, 0.07, 0, 0.035, 0]]);
	fd_sound_add("coin", [[988, 988, 0.07, 0, 0.05, 0], [1319, 1319, 0.2, 0, 0.05, 0.07]]);
	fd_sound_add("hit", [[200, 45, 0.28, 2, 0.2, 0], [90, 40, 0.3, 0, 0.12, 0]]);
	fd_sound_add("buy", [[523, 523, 0.12, 0, 0.045, 0], [659, 659, 0.12, 0, 0.045, 0.08], [784, 784, 0.12, 0, 0.045, 0.16], [1047, 1047, 0.12, 0, 0.045, 0.24]]);
	fd_sound_add("power", [[659, 659 * 1.02, 0.1, 1, 0.13, 0], [880, 880 * 1.02, 0.1, 1, 0.13, 0.06], [1175, 1175 * 1.02, 0.1, 1, 0.13, 0.12]]);
	fd_sound_add("pop", [[900, 180, 0.12, 1, 0.2, 0]]);
	fd_sound_add("caw", [[620, 380, 0.12, 2, 0.05, 0], [580, 340, 0.14, 2, 0.05, 0.16]]);
	fd_sound_add("medal", [[784, 784, 0.16, 1, 0.12, 0], [988, 988, 0.16, 1, 0.12, 0.07], [1175, 1175, 0.16, 1, 0.12, 0.14], [1568, 1568, 0.16, 1, 0.12, 0.21]]);
	fd_sound_add("tap", [[440, 520, 0.05, 1, 0.1, 0]]);
	fd_sound_add("no", [[170, 130, 0.14, 0, 0.05, 0]]);
}

function fd_sound_add(name, notes) {
	var rate = 22050;
	var seconds = 0;
	for (var n = 0; n < array_length(notes); n++) seconds = max(seconds, notes[n][5] + notes[n][2]);
	var total = ceil(seconds * rate);
	var mix = array_create(total, 0);
	for (var n = 0; n < array_length(notes); n++) {
		var note = notes[n];
		var from = note[0], ratio = note[1] / note[0], time = note[2], wave = note[3], volume = note[4];
		var first = floor(note[5] * rate);
		var count = floor(time * rate);
		var fade = 0.0001 / volume;
		var phase = 0;
		for (var i = 0; i < count; i++) {
			var t = i / count;
			phase = frac(phase + from * power(ratio, t) / rate);
			var v;
			if (wave == 0) v = phase < 0.5 ? 1 : -1;
			else if (wave == 1) v = phase < 0.25 ? 4 * phase : (phase < 0.75 ? 2 - 4 * phase : 4 * phase - 4);
			else v = 2 * frac(phase + 0.5) - 1;
			mix[first + i] += v * volume * power(fade, t);
		}
	}
	var data = buffer_create(total * 2, buffer_fixed, 2);
	for (var i = 0; i < total; i++) buffer_write(data, buffer_s16, clamp(mix[i], -1, 1) * 32767);
	global.snd[$ name] = audio_create_buffer_sound(data, buffer_s16, rate, 0, total * 2, audio_mono);
}

function fd_sound(name) {
	if (SV.sound && global.lcg == 0 && global.snd_ready) audio_play_sound(global.snd[$ name], 1, false);
}
