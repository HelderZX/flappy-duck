// O menu inicial e o voo que o liga à partida: o pato escolhido em cima de um tronco e, no lago, os outros patos já comprados.
// Os desenhos são feitos em tools/menu.py.

#macro MENU global.menu
#macro MENU_X 60         // o canto do fundo que o menu mostra (o mesmo que VIEW em tools/menu.py)
#macro MENU_Y 36
#macro SHORE 262         // linha da margem do lago
#macro PERCH 206         // topo do tronco onde está o pato
#macro INTRO 75          // passos do voo do tronco até ao sítio de jogo
#macro LEFT_ON 108       // onde está o pato no menu
#macro PERCHED 198       // altura do pato lá em cima

function fd_new_menu() {
	MENU = {
		sky: fd_menu_sky(), wing: -1, rest: 90,
		crow: undefined, crowIn: 300, swimmers: [], brood: { x: 70, dir: 1 },
	};
	global.scroll = MENU_X;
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

// Jogar: o pato levanta voo do tronco e a partida começa ali mesmo, sem mudar de ecrã
function fd_play() {
	if (is_struct(global.transition)) return;
	var scroll = global.scroll;
	fd_new_game();
	global.scroll = scroll;
	G.paused = false;
	G.resuming = 0;
	G.intro = 0;
	G.wait = COUNT * 3;
	G.wing = 0;
	fd_burst(LEFT_ON, PERCHED, 9, global.ducks[SV.skin].feathers, 1.6, 0.015);
	fd_sound("flap");
}

// 0 no menu, 1 já em jogo; arranca e chega devagar
function fd_intro_ease() {
	var t = G.intro / INTRO;
	return t * t * (3 - 2 * t);
}

function fd_step_intro() {
	var g = G;
	fd_step_menu();
	g.intro++;
	g.vel = 2 * fd_intro_ease();
	g.slid += g.vel;
	global.scroll += g.vel / 2;
	if (g.intro == 24) fd_sound("flap");
	if (g.intro == INTRO) fd_sound("tap");
}

// O caminho do pato: salta para a frente, sobe em arco e deixa-se apanhar pela câmara
function fd_intro_path(t) {
	var k = 1 - (1 - t) * (1 - t);
	k = lerp(k, t * t * (3 - 2 * t), 0.5);
	var i = 1 - k;
	var a = i * i * i, b = 3 * i * i * k, c = 3 * i * k * k, d = k * k * k;
	return [a * LEFT_ON + b * 150 + c * 80 + d * DUCK_X, a * PERCHED + b * 130 + c * 130 + d * 200];
}

function fd_step_menu() {
	var m = MENU;
	if (m.wing >= 0) {
		m.wing += 1 / 3;
		if (m.wing > 9) m.wing = -1;
	}
	// Pousado, sacode as asas de vez em quando
	m.rest--;
	if (m.rest <= 0) { m.wing = 0; m.rest = 200 + floor(fd_random() * 240); }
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

// O reflexo ondula em faixas, mais largas e mais soltas quanto mais perto, com brilhos que acendem e apagam
function fd_draw_water(slid, shore) {
	var a = fd_art("lake");
	fd_piece("lake", 0, 0, a.w, 5, -6 - slid, shore, a.w, 5, MENU.sky);
	var row = 5;
	while (row < a.h && shore + row < VIEW_H) {
		var thick = min(a.h - row, 2 + floor(row / 45));
		var sway = fd_round(sin(global.frame / 26 + row * 0.3) * (1.2 + row / 45));
		fd_piece("lake", 0, row, a.w, thick, -6 - slid + sway, shore + row, a.w, thick, MENU.sky);
		row += thick;
	}
	var lights = [0x9fdcf5, 0xf7b98a, 0x8fa6e0, 0xffe3df];
	var light = fd_rgb(lights[MENU.sky]);
	for (var i = 0; i < 26; i++) {
		// Cada brilho vive 150 passos e volta a nascer noutro sítio
		var age = global.frame + i * 47;
		var life = (age mod 150) / 150;
		var turn = floor(age / 150) + i * 13;
		var near = frac(turn * 0.618);
		var long = fd_round(sin(life * pi) * (5 + near * 11));
		var gx = frac(turn * 0.377 + i * 0.21) * (W + 60) - 20 + life * 8;
		fd_rect(fd_round(gx - long / 2 - slid), shore + 9 + fd_round(near * near * 150), long, 1, light, 0.55 * sin(life * pi));
	}
}

// slid: quanto o mundo já andou para a esquerda; sink: quanto o lago já desceu
function fd_draw_lake(slid, sink) {
	var m = MENU;
	var shore = TOP + SHORE + sink;
	var deep = fd_menu_row() - TOP - SHORE;
	fd_draw_water(slid, shore);
	fd_draw("reeds", 0, 5 - slid, shore - 15);
	fd_draw("reeds", 0, 197 - slid, shore - 12);
	fd_draw("lily", 1, 180 - slid, shore + deep * 0.3 - 6 + fd_round(sin(global.frame / 30)));
	// O tronco do pato escolhido, cortado na linha de água
	var wet = shore + fd_round(deep * 0.2);
	var tall = SHORE - PERCH + fd_round(deep * 0.2);
	fd_piece("trunk_down", 0, 0, 48, tall, LEFT_ON - 24 - slid, wet - tall, 48, tall);
	// A água a bater no tronco: um anel que abre e se desfaz
	fd_rect(LEFT_ON - 15 - slid, wet, 30, 1, fd_rgb(0xbfe3f2), 0.8);
	var ring = (global.frame mod 110) / 110;
	var open = fd_round(12 + ring * 12);
	fd_rect(LEFT_ON - open - slid, wet + 2 + fd_round(ring * 2), open * 2, 1, fd_rgb(0xbfe3f2), 0.5 * (1 - ring));
	// Do fundo para a frente, para os de trás ficarem tapados pelos da frente
	var at = [0.36, 0.6, 0.78];
	for (var i = 0; i < 3; i++) {
		var s = m.swimmers[i];
		if (s.n >= 0) fd_draw_swimmer("swim_" + global.ducks[s.n].sprite, s.x - slid, shore + fd_round(deep * at[i]), s.dir, i);
	}
	fd_draw("lily", 0, 16 - slid, shore + deep * 0.72 + fd_round(sin(global.frame / 30 + 2)));
	for (var i = 0; i < 3; i++) fd_draw_swimmer("swim_duckling", m.brood.x - m.brood.dir * i * 15 - slid, shore + fd_round(deep * 0.9), m.brood.dir, i * 0.7);
}

// O menu todo menos o pato. away vai de 0 a 1 no arranque da partida: a câmara sobe, o lago fica para
// baixo e o resto sai pelo lado mais perto
function fd_draw_menu(away, slid) {
	var m = MENU;
	var sky = global.skies[m.sky];
	fd_background(sky, -MENU_Y * (1 - away));
	if (is_struct(m.crow)) {
		var wings = [0, 1, 2, 1];
		fd_draw(sky == "sky_night" ? "crow_night" : "crow", wings[floor(m.crow.t) mod 4], m.crow.x - 21 - slid, TOP + m.crow.y - 22 + sin(m.crow.t / 3) * 4);
	}
	fd_draw_lake(slid, away * (VIEW_H - TOP - PERCH + 4));
	fd_draw("logo", 0, 48, TOP + 48 + sin(global.frame / 45) * 3 - away * (TOP + 124));

	var out = min(1, away * 2);
	if (SV.record > 0) fd_draw_sign("board_home_record", SV.record, 8, -out * (SAFE + 36));
	if (SV.coins > 0) fd_draw_sign("board_home_coins", SV.coins, W - 8 - fd_art("board_home_coins").w + (4 - fd_digits(SV.coins)) * 8, -out * (SAFE + 36));
	fd_button("sound", out * 66);
	fd_button("play", out * 66);
	fd_button("store", out * 66);
	// O número da versão, para se ver logo se o jogo instalado é o último
	var pre = fd_art("label_version").w + 1;
	var wide = pre + string_length(string(VERSION)) * 8 - 1;
	var left = fd_round((W - wide) / 2);
	fd_draw("label_version", 0, left, VIEW_H - 15 + out * 66);
	fd_number("numbers2", VERSION, left + pre + (wide - pre) / 2, VIEW_H - 15 + out * 66, 1);
}

function fd_draw_home() {
	fd_draw_menu(0, 0);
	fd_duck(SV.skin, MENU.wing < 0 ? 0 : MENU.wing, LEFT_ON, TOP + PERCHED, 1, 0);
}

function fd_draw_intro() {
	var g = G;
	var t = g.intro / INTRO;
	var away = fd_intro_ease();
	fd_draw_menu(away, g.slid);
	fd_draw_bits();
	var at = fd_intro_path(t);
	var next = fd_intro_path(min(1, t + 0.02));
	var hover = sin(global.frame / 8) * 2 * t;
	fd_duck(SV.skin, g.wing < 0 ? 0 : g.wing, at[0], TOP + at[1] + hover, 1, clamp((at[1] - next[1]) * 6, -10, 15));
	var come = -60 * (1 - max(0, away * 2 - 1));
	fd_points_board(come);
	if (!g.paused) fd_draw("button_pause", 0, fd_button_at("pause")[0], fd_button_at("pause")[1] + come);
}

// Os quadros têm todos a largura do de quatro algarismos, com a placa encostada à esquerda
function fd_draw_sign(name, n, dx, dy) {
	var digits = fd_digits(n);
	fd_draw(name, digits - 1, dx, SAFE + 8 + dy);
	var right = dx + fd_art(name).w - (4 - digits) * 8 - 8;
	fd_number_ending(n, right, SAFE + 15 + dy);
}
