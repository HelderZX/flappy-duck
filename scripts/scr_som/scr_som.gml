// Progresso guardado e sons.

function fd_load() {
	global.save = { record: 0, coins: 0, skin: 0, owned: [true], sound: true };
	if (global.lcg != 0 || !file_exists("save.json")) return;
	try {
		var file = file_text_open_read("save.json");
		var old = json_parse(file_text_read_string(file));
		file_text_close(file);
		if (is_numeric(old[$ "record"])) SV.record = old.record;
		if (is_numeric(old[$ "coins"])) SV.coins = old.coins;
		if (is_array(old[$ "owned"])) SV.owned = old.owned;
		if (is_numeric(old[$ "skin"]) && old.skin < array_length(global.ducks)) SV.skin = old.skin;
		// Já houve mais oito patos, do lugar 6 em diante: quem os comprou recebe as moedas de volta
		var paid = [40, 200, 300, 500, 600, 1000, 1200, 1500];
		var ducks = array_length(global.ducks);
		for (var i = ducks; i < array_length(SV.owned); i++) {
			if (SV.owned[i] == true && i - ducks < 8) SV.coins = min(MAX_COINS, SV.coins + paid[i - ducks]);
		}
		if (array_length(SV.owned) > ducks) array_resize(SV.owned, ducks);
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
	// O grasnar: sobe depressa e cai devagar, com a voz presa no nariz
	fd_sound_add("quack", [[340, 480, 0.045, 3, 0.15, 0, 1], [480, 310, 0.17, 3, 0.15, 0.045, 0.55], [240, 155, 0.17, 2, 0.04, 0.045, 0.55]]);
	fd_sound_add("quack_small", [[420, 560, 0.035, 3, 0.09, 0, 1], [560, 400, 0.1, 3, 0.09, 0.035, 0.5]]);
	fd_sound_add("cricket", [[4300, 4300, 0.022, 1, 0.022, 0, 0.6], [4300, 4300, 0.022, 1, 0.022, 0.04, 0.6], [4300, 4300, 0.022, 1, 0.022, 0.08, 0.6]]);
}

// Cada nota: de que tom a que tom, duração, onda (0 quadrada, 1 triangular, 2 serra, 3 pulso estreito),
// volume, quando começa e, se for preciso, a parte da nota que se aguenta cheia antes de se apagar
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
		var hold = array_length(note) > 6 ? note[6] : 0;
		var phase = 0;
		for (var i = 0; i < count; i++) {
			var t = i / count;
			phase = frac(phase + from * power(ratio, t) / rate);
			var v;
			if (wave == 0) v = phase < 0.5 ? 1 : -1;
			else if (wave == 1) v = phase < 0.25 ? 4 * phase : (phase < 0.75 ? 2 - 4 * phase : 4 * phase - 4);
			else if (wave == 2) v = 2 * frac(phase + 0.5) - 1;
			else v = phase < 0.12 ? 1 : -0.14;
			mix[first + i] += v * volume * (t < hold || hold >= 1 ? 1 : power(fade, (t - hold) / (1 - hold)));
		}
	}
	var data = buffer_create(total * 2, buffer_fixed, 2);
	for (var i = 0; i < total; i++) buffer_write(data, buffer_s16, clamp(mix[i], -1, 1) * 32767);
	global.snd[$ name] = audio_create_buffer_sound(data, buffer_s16, rate, 0, total * 2, audio_mono);
}

function fd_sound(name) {
	if (SV.sound && global.lcg == 0 && global.snd_ready) audio_play_sound(global.snd[$ name], 1, false);
}

// A música do menu e da loja, feita de instrumentos gravados por tools/musica.py. Na partida cala-se.
// Toca baixo, por trás dos efeitos: o volume foi acertado em relação a eles.
#macro MUSIC_GAIN 0.08
#macro MUSIC_FADE 350

function fd_music() {
	if (global.lcg != 0 || !global.snd_ready) return;
	var want = SV.sound && !os_is_paused() && (global.screen == "home" || global.screen == "shop");
	if (want && !global.music_on) {
		if (global.music == -1 || !audio_is_playing(global.music)) global.music = audio_play_sound(snd_musica_menu, 2, true, 0);
		audio_sound_gain(global.music, MUSIC_GAIN, MUSIC_FADE);
		global.music_on = true;
	} else if (!want && global.music_on) {
		audio_sound_gain(global.music, 0, MUSIC_FADE);
		global.music_off_at = current_time + MUSIC_FADE + 50;
		global.music_on = false;
	}
	// Depois de se apagar, pára de vez: da próxima vez começa do princípio
	if (!global.music_on && global.music != -1 && current_time > global.music_off_at) {
		audio_stop_sound(global.music);
		global.music = -1;
	}
}
