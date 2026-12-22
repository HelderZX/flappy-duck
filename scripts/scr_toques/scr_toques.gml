// Botões, toques, teclado e o tamanho do ecrã.

// Onde está cada botão, em que ecrã, que desenho usa e o que faz
function fd_button_on(name) {
	switch (name) {
		case "store": case "sound": return global.screen == "home";
		case "exit": case "previous": case "next": case "buy": return global.screen == "shop";
		case "pause": return global.screen == "game" && !G.dead && !G.paused;
		case "leave": case "resume": case "mute": return fd_on_break();
		case "home": case "again": case "shop": return global.screen == "game" && fd_is_over();
	}
	return false;
}

function fd_button_at(name) {
	switch (name) {
		case "store": return [164, 34 + SAFE];
		case "sound": return [164, 83 + SAFE];
		case "exit": return [26, TOP + 26];
		case "previous": return [44, TOP + 217];
		case "next": return [128, TOP + 217];
		case "buy": return [44, TOP + 296];
		case "pause": return [166, SAFE + 6];
		case "leave": return [16, fd_pause_top() + 60];
		case "resume": return [66, fd_pause_top() + 60];
		case "mute": return [156, fd_pause_top() + 60];
		case "home": return [16, fd_end_top() + 114];
		case "again": return [66, fd_end_top() + 114];
		case "shop": return [156, fd_end_top() + 114];
	}
	return [0, 0];
}

function fd_button_art(name) {
	switch (name) {
		case "store": case "shop": return ["store", 0];
		case "sound": case "mute": return ["sound", SV.sound ? 0 : 2];
		case "exit": return ["exit", 0];
		case "previous": return ["previous", 0];
		case "next": return ["next", 0];
		case "buy": return ["choose", !fd_owned(fd_shown()) ? 0 : (fd_shown() == SV.skin ? 4 : 2)];
		case "pause": return ["pause", 0];
		case "leave": case "home": return ["home", 0];
		case "resume": return ["resume", 0];
		case "again": return ["again", 0];
	}
	return ["store", 0];
}

function fd_button_run(name) {
	switch (name) {
		case "store": case "shop": fd_go_to(fd_open_shop); break;
		case "sound": case "mute": fd_toggle_sound(); break;
		case "exit": case "home": fd_go_to(fd_go_home); break;
		case "previous": fd_turn(-1); break;
		case "next": fd_turn(1); break;
		case "buy": fd_buy(); break;
		case "pause": fd_pause(); break;
		case "leave": fd_leave(); break;
		case "resume": fd_resume(); break;
		case "again": fd_new_game(); break;
	}
}

// O botão que está debaixo de um ponto, ou "" se não houver
function fd_button_under(px, py) {
	for (var i = 0; i < array_length(global.buttons); i++) {
		var name = global.buttons[i];
		if (!fd_button_on(name)) continue;
		var at = fd_button_at(name);
		var a = fd_art("button_" + fd_button_art(name)[0]);
		if (px > at[0] - 2 && px < at[0] + a.w + 2 && py > at[1] - 3 && py < at[1] + a.h + 3) return name;
	}
	return "";
}

function fd_press() {
	if (is_struct(global.transition) || global.screen != "game" || G.paused || G.dead) return;
	fd_flap();
}

function fd_input() {
	var px = (device_mouse_x_to_gui(0) - global.ox) / global.css;
	var py = (device_mouse_y_to_gui(0) - global.oy) / global.css;
	var moving = is_struct(global.transition);

	if (device_mouse_check_button_pressed(0, mb_left) && !is_struct(global.down) && !is_struct(global.pending)) {
		global.down = { x: px, y: py, name: moving ? "" : fd_button_under(px, py), home: global.screen == "home" && !moving };
		global.held = global.down.name;
		if (global.held == "") fd_press();
		else {
			fd_sound("tap");
			// A pausa é logo ao tocar: esperar pelo botão a afundar custava a partida
			if (global.held == "pause") {
				global.held = "";
				global.down.name = "";
				fd_pause();
			}
		}
	}
	var from = global.down;
	if (is_struct(from)) {
		// Sair de cima do botão desiste dele; voltar retoma
		if (from.name != "") global.held = fd_button_under(px, py) == from.name ? from.name : "";
		if (!device_mouse_check_button(0, mb_left)) {
			var name = global.held;
			global.down = undefined;
			global.held = "";
			if (!is_struct(global.transition)) {
				if (global.screen == "shop" && abs(px - from.x) > 24 && name == "") fd_turn(px < from.x ? 1 : -1);
				else if (name != "") global.pending = { name: name, left: 6 };
				else if (from.home && from.name == "" && global.screen == "home") fd_new_game();
			}
		}
	}

	if (keyboard_check_pressed(vk_escape)) fd_back();
	// Botão "voltar" do telemóvel: no início, sai do jogo
	else if (keyboard_check_pressed(vk_backspace)) { if (!fd_back()) game_end(); }
	else if (keyboard_check_pressed(ord("P")) && global.screen == "game" && !G.dead && !moving) {
		if (G.paused) fd_resume(); else fd_pause();
	}
	else if (keyboard_check_pressed(vk_space) || keyboard_check_pressed(vk_up) || keyboard_check_pressed(vk_enter)) {
		if (moving) return;
		if (global.screen == "shop") fd_buy();
		else if (global.screen == "home" || fd_is_over()) fd_new_game();
		else if (G.paused) fd_resume();
		else fd_press();
	}
	else if (global.screen == "shop" && !moving && keyboard_check_pressed(vk_left)) fd_turn(-1);
	else if (global.screen == "shop" && !moving && keyboard_check_pressed(vk_right)) fd_turn(1);

	// Sair da aplicação a meio de uma partida deixa-a em pausa
	if (global.test == "" && (os_is_paused() || !window_has_focus()) && global.screen == "game" && !G.dead && !G.paused) fd_pause();
}

// Em ecrãs mais altos do que 216 × 384 mostra-se mais céu e mais chão, até 500 de altura
function fd_resize() {
	var w = window_get_width();
	var h = window_get_height();
	if (w <= 0 || h <= 0) return;
	global.win_w = w;
	global.win_h = h;
	VIEW_H = clamp(ceil(W * h / w), H, 500);
	TOP = floor((VIEW_H - H) / 2);
	// Por excesso, para não ficar uma linha vazia no fundo; o que sobra é cortado
	global.css = max(min(w / W, h / VIEW_H), (VIEW_H > H && VIEW_H < 500) ? w / W : 0);
	global.k = max(1, fd_round(global.css));
	global.ox = floor((w - W * global.css) / 2);
	global.oy = floor((h - VIEW_H * global.css) / 2);
	if (surface_exists(global.surf)) surface_free(global.surf);
	global.surf = -1;
	display_set_gui_maximise(1, 1, 0, 0);
}
