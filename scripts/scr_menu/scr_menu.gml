// O menu inicial: o pato escolhido em cima de um tronco e, no lago, os outros patos já comprados.
// Os desenhos são feitos em tools/menu.py.

#macro MENU global.menu
#macro MENU_X 60         // o canto do fundo que o menu mostra (o mesmo que VIEW em tools/menu.py)
#macro MENU_Y 36
#macro SHORE 262         // linha da margem do lago
#macro PERCH 206         // topo do tronco onde está o pato
#macro TAKEOFF 22        // passos entre o toque em Jogar e a cortina

function fd_new_menu() {
	MENU = {
		sky: fd_menu_sky(), fly: -1, x: 0, y: 0, vsp: 0, wing: -1, rest: 90, bits: [],
		crow: undefined, crowIn: 300, swimmers: [], brood: { x: 70, dir: 1 },
	};
	var from = [150, 52, 104];
	for (var i = 0; i < 3; i++) {
		array_push(MENU.swimmers, { n: -1, x: 0, dir: 1, pace: 0.1, wait: 0 });
		fd_swim_in(i);
		MENU.swimmers[i].x = from[i];
	}
}

// O céu do menu é o da hora a que se joga
function fd_menu_sky() {
	if (global.test != "") return 0;
	var hour = current_hour;
	if (hour >= 6 && hour < 8) return 3;
	if (hour >= 8 && hour < 17) return 0;
	if (hour >= 17 && hour < 20) return 1;
	return 2;
}

// Entra no lago um pato já comprado que não esteja à vista
function fd_swim_in(i) {
	var free = [];
	for (var n = 0; n < array_length(global.ducks); n++) {
		if (!fd_owned(n) || n == SV.skin) continue;
		var seen = false;
		for (var j = 0; j < array_length(MENU.swimmers); j++) if (MENU.swimmers[j].n == n) seen = true;
		if (!seen) array_push(free, n);
	}
	var s = MENU.swimmers[i];
	s.n = array_length(free) > 0 ? free[floor(fd_random() * array_length(free))] : -1;
	s.dir = fd_random() < 0.5 ? -1 : 1;
	s.pace = 0.1 + fd_random() * 0.1;
	s.x = s.dir > 0 ? -26 : W + 26;
	s.wait = 60 + floor(fd_random() * 240);
}

// Jogar: o pato levanta voo do tronco e só depois passa a cortina
function fd_play() {
	if (MENU.fly >= 0 || is_struct(global.transition)) return;
	MENU.fly = 0;
	fd_menu_flap();
	var colors = global.ducks[SV.skin].feathers;
	for (var i = 0; i < 9; i++) {
		array_push(MENU.bits, { x: fd_random() * 16 - 8, y: 4, vx: fd_random() * 2 - 1.2, vy: -fd_random() * 1.4, life: 30 + fd_random() * 20,
			color: fd_rgb(colors[i mod array_length(colors)]) });
	}
}

function fd_menu_flap() {
	MENU.vsp = -3.3;
	MENU.wing = 0;
	fd_sound("flap");
}

function fd_step_menu() {
	var m = MENU;
	if (m.wing >= 0) {
		m.wing += 1 / 3;
		if (m.wing > 9) m.wing = -1;
	}
	if (m.fly >= 0) {
		m.fly++;
		m.vsp += 0.2;
		m.x += 0.5 + m.fly * 0.05;
		m.y += m.vsp;
		if (m.fly mod 18 == 0) fd_menu_flap();
		if (m.fly == TAKEOFF) fd_go_to(fd_new_game);
	} else {
		// Sentado, sacode as asas de vez em quando
		m.rest--;
		if (m.rest <= 0) { m.wing = 0; m.rest = 200 + floor(fd_random() * 240); }
	}
	for (var i = array_length(m.bits) - 1; i >= 0; i--) {
		var b = m.bits[i];
		b.x += b.vx; b.y += b.vy; b.vy += 0.03; b.vx *= 0.96; b.life--;
		if (b.life <= 0) array_delete(m.bits, i, 1);
	}
	for (var i = 0; i < array_length(m.swimmers); i++) {
		var s = m.swimmers[i];
		if (s.wait > 0 && (s.x < -25 || s.x > W + 25)) { s.wait--; continue; }
		s.x += s.dir * s.pace;
		if (s.x < -26 || s.x > W + 26) fd_swim_in(i);
	}
	m.brood.x += m.brood.dir * 0.14;
	if (m.brood.x < -50 || m.brood.x > W + 50) m.brood.dir = -m.brood.dir;
	if (is_struct(m.crow)) {
		m.crow.x -= 0.9;
		m.crow.t += 0.16;
		if (m.crow.x < -30) { m.crow = undefined; m.crowIn = 700 + floor(fd_random() * 600); }
	} else {
		m.crowIn--;
		if (m.crowIn <= 0) m.crow = { x: W + 24, y: 22 + fd_random() * 14, t: 0 };
	}
}

// A linha de botões, em baixo
function fd_menu_row() {
	return VIEW_H - 62;
}

function fd_draw_swimmer(name, cx, water, dir, beat) {
	var a = fd_art(name);
	var bob = sin(global.frame / 22 + beat * 2) > 0.4 ? 1 : 0;
	fd_draw(name, (floor(global.frame / 26 + beat) mod 2) + (dir < 0 ? 2 : 0), cx - floor(a.w / 2), water - (a.h - 12) + bob);
}

function fd_draw_lake() {
	var m = MENU;
	var shore = TOP + SHORE;
	var deep = fd_menu_row() - shore;
	fd_draw("lake", m.sky, 0, shore);
	fd_draw("reeds", 0, 5, shore - 15);
	fd_draw("reeds", 0, 197, shore - 12);
	fd_draw("lily", 1, 180, shore + deep * 0.3 - 6);
	// O tronco do pato escolhido, cortado na linha de água
	var wet = shore + fd_round(deep * 0.2);
	var tall = wet - TOP - PERCH;
	fd_piece("trunk_down", 0, 0, 48, tall, 84, TOP + PERCH, 48, tall);
	fd_rect(92, wet, 32, 1, fd_rgb(0xbfe3f2), 0.8);
	fd_rect(97, wet + 2, 22, 1, fd_rgb(0xbfe3f2), 0.4);
	// Do fundo para a frente, para os de trás ficarem tapados pelos da frente
	var at = [0.36, 0.6, 0.78];
	for (var i = 0; i < 3; i++) {
		var s = m.swimmers[i];
		if (s.n >= 0) fd_draw_swimmer("swim_" + global.ducks[s.n].sprite, s.x, shore + fd_round(deep * at[i]), s.dir, i);
	}
	fd_draw("lily", 0, 16, shore + deep * 0.72);
	for (var i = 0; i < 3; i++) fd_draw_swimmer("swim_duckling", m.brood.x - m.brood.dir * i * 15, shore + fd_round(deep * 0.9), m.brood.dir, i * 0.7);
}

function fd_draw_home() {
	var m = MENU;
	var sky = global.skies[m.sky];
	fd_rect(0, 0, W, TOP, fd_rgb(global.edges[$ sky][0]), 1);
	fd_draw(sky, 0, -MENU_X, TOP - MENU_Y);
	if (is_struct(m.crow)) {
		var wings = [0, 1, 2, 1];
		fd_draw(sky == "sky_night" ? "crow_night" : "crow", wings[floor(m.crow.t) mod 4], m.crow.x - 21, TOP + m.crow.y - 22 + sin(m.crow.t / 3) * 4);
	}
	fd_draw_lake();

	fd_draw("logo", 0, 48, TOP + 48 + sin(global.frame / 45) * 3);

	if (SV.record > 0) fd_draw_sign("board_home_record", SV.record, 8);
	if (SV.coins > 0) {
		var digits = fd_digits(SV.coins);
		fd_draw_sign("board_home_coins", SV.coins, W - 8 - fd_art("board_home_coins").w + (4 - digits) * 8);
	}
	fd_button("sound", 0);
	fd_button("play", 0);
	fd_button("store", 0);
	// O número da versão, para se ver logo se o jogo instalado é o último
	var pre = fd_art("label_version").w + 1;
	var wide = pre + string_length(string(VERSION)) * 8 - 1;
	var left = fd_round((W - wide) / 2);
	fd_draw("label_version", 0, left, VIEW_H - 15);
	fd_number("numbers2", VERSION, left + pre + (wide - pre) / 2, VIEW_H - 15, 1);
	for (var i = 0; i < array_length(m.bits); i++) {
		var b = m.bits[i];
		fd_rect(floor(108 + b.x), floor(TOP + PERCH - 8 + b.y), 3, 2, b.color, 1);
	}
	fd_duck(SV.skin, m.wing < 0 ? 0 : m.wing, 108 + m.x, TOP + PERCH - 8 + m.y, 1, m.fly < 0 ? 0 : clamp(-m.vsp * 5, -10, 15));
}

// Os quadros têm todos a largura do de quatro algarismos, com a placa encostada à esquerda
function fd_draw_sign(name, n, dx) {
	var digits = fd_digits(n);
	fd_draw(name, digits - 1, dx, SAFE + 8);
	var right = dx + fd_art(name).w - (4 - digits) * 8 - 8;
	fd_number_ending(n, right, SAFE + 15);
}
