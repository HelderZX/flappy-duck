// O desenho de cada ecrã. Tudo é pintado numa tela de 216 pixels de largura, ampliada um número
// inteiro de vezes, para os pixels ficarem todos do mesmo tamanho.

// Acertar com os pixels do ecrã; sem isto aparecem restos do desenho vizinho nas bordas
function fd_snap(v) {
	return fd_round(v * global.k) / global.k;
}

function fd_draw(name, i, dx, dy) {
	var a = fd_art(name);
	draw_sprite_ext(a.spr, clamp(floor(i), 0, a.n - 1), fd_snap(dx + global.sx) + a.ox, fd_snap(dy + global.sy) + a.oy, 1, 1, 0, c_white, global.alpha);
}

// Um pedaço de um desenho, esticado: serve para prolongar o que o original cortava em 384
function fd_piece(name, px, py, pw, ph, dx, dy, w, h, i = 0) {
	if (w <= 0 || h <= 0) return;
	draw_sprite_part_ext(fd_art(name).spr, i, px, py, pw, ph, fd_snap(dx + global.sx), fd_snap(dy + global.sy), w / pw, h / ph, c_white, global.alpha);
}

function fd_rect(dx, dy, w, h, color, alpha) {
	if (w <= 0 || h <= 0) return;
	draw_sprite_ext(spr_pixel, 0, dx + global.sx, dy + global.sy, w, h, 0, color, alpha);
}

function fd_number(font, n, cx, dy, sep) {
	var digits = string(n);
	var w = fd_art(font).w;
	var dx = fd_round(cx - (string_length(digits) * (w + sep) - sep) / 2);
	for (var i = 1; i <= string_length(digits); i++) {
		fd_draw(font, real(string_char_at(digits, i)), dx, dy);
		dx += w + sep;
	}
}

// Encostado à direita
function fd_number_ending(n, right, dy) {
	fd_number("numbers2", n, right - (fd_digits(n) * 8 - 1) / 2, dy, 1);
}

// O fundo, do mais longe para o mais perto: cada camada anda ao seu passo e tem um quadro por hora do dia.
// Ao mudar de hora, `next` aparece por cima camada a camada, para nunca se ver um pinheiro transparente.
function fd_background(sky, dy = 0, next = 0, fade = 0) {
	var layers = global.layers;
	for (var i = 0; i < array_length(layers); i++) {
		var l = layers[i];
		var w = fd_art(l.name).w;
		// Uma folga à esquerda para o tremor do choque
		var from = -((global.scroll * l.speed + global.frame * l.drift) mod w);
		if (from > -8) from -= w;
		for (var dx = from; dx < W + 8; dx += w) {
			fd_draw(l.name, sky, dx, TOP + l.y + dy);
			if (fade <= 0) continue;
			global.alpha = fade;
			fd_draw(l.name, next, dx, TOP + l.y + dy);
			global.alpha = 1;
		}
	}
}

function fd_trunk_up(tx, ty) {
	var at = TOP + ty;
	for (var e = at; e > 0; e -= 130) fd_piece("trunk_up", 0, 70, 48, 130, tx - 24, e - 130, 48, 130);
	fd_draw("trunk_up", 0, tx - 24, at);
}

function fd_trunk_down(tx, ty) {
	var at = TOP + ty;
	for (var from = at + 244; from < VIEW_H; from += 85) fd_piece("trunk_down", 0, 157, 48, 85, tx - 24, from, 48, 85);
	fd_draw("trunk_down", 0, tx - 24, at);
}

// A placa do jogo: moldura prateada inteira, de qualquer tamanho
function fd_frame(dx, dy, w, h) {
	var c = 7, mid = 3;
	var at = [0, c, c + mid];
	var px = [dx, dx + c, dx + w - c], py = [dy, dy + c, dy + h - c];
	var wide = [c, w - 2 * c, c], tall = [c, h - 2 * c, c];
	for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
		fd_piece("frame", at[i], at[j], i == 1 ? mid : c, j == 1 ? mid : c, px[i], py[j], wide[i], tall[j]);
	}
}

// Placa pequena com um desenho e um número: recorde, moedas, preço
function fd_sign_w(icon, n) {
	return (icon == "coin" ? 13 : fd_art(icon).w) + 18 + fd_digits(n) * 8;
}

function fd_sign(icon, n, dx, dy, shake = 0) {
	var w = fd_sign_w(icon, n);
	fd_frame(dx, dy, w, 25);
	// A moeda tem folga à volta no desenho
	if (icon == "coin") fd_draw(icon, 0, dx + 1, dy - 1);
	else fd_draw(icon, 0, dx + 8, dy + floor((25 - fd_art(icon).h) / 2));
	fd_number_ending(n, dx + w - 8 + shake, dy + 7);
}

// Os pontos, ao centro
function fd_points_board(dy = 0) {
	var g = G;
	var w = fd_digits(g.points) * 13 + 20;
	fd_frame(fd_round((W - w) / 2), SAFE + 4 + dy, w, 34);
	fd_number("numbers", g.points, W / 2, SAFE + 12 + dy - (g.bump > 4 ? 2 : (g.bump > 0 ? 1 : 0)), 2);
}

// O poder em uso
function fd_power_board() {
	var p = G.boost;
	if (!is_struct(p) || G.dead) return;
	if (p.left < 90 && global.frame mod 16 < 6) return;
	fd_frame(8, SAFE + 4, 34, 34);
	var a = fd_art(p.name);
	var dx = 25 - floor(a.w / 2), dy = SAFE + 21 - floor(a.h / 2);
	// O próprio desenho apaga-se de cima para baixo à medida que o tempo passa
	draw_sprite_ext(a.spr, 0, fd_snap(dx), fd_snap(dy), 1, 1, 0, fd_rgb(0x3c5560), 1);
	var left = ceil(a.h * p.left / p.total);
	fd_piece(p.name, 0, a.h - left, a.w, left, dx, dy + a.h - left, a.w, left);
}

function fd_button(name, dy) {
	var at = fd_button_at(name);
	var art = fd_button_art(name);
	// O pato já escolhido fica com o botão em baixo
	var sunk = global.held == name || (is_struct(global.pending) && global.pending.name == name) || (art[0] == "choose" && art[1] == 4);
	fd_draw("button_" + art[0], art[1] + (sunk ? 1 : 0), at[0], at[1] + dy);
}

// Um pato pelo centro do corpo, que é por onde roda e cresce
function fd_duck(n, i, cx, cy, size, angle, tint = c_white) {
	var a = fd_art(global.ducks[n].sprite);
	draw_sprite_ext(a.spr, clamp(floor(i), 0, a.n - 1), fd_snap(cx + global.sx), fd_snap(cy + global.sy), size, size, angle, tint, 1);
}

function fd_draw_duck() {
	var g = G;
	var hover = g.wait > 0 ? sin(global.frame / 8) * 2 : 0;
	fd_duck(SV.skin, g.wing < 0 ? 0 : g.wing, DUCK_X, TOP + g.y + hover, 1, g.angle);
	if (g.shield) fd_draw("bubble", 0, DUCK_X - 21, TOP + g.y + hover - 21);
}

function fd_draw_bits(bits) {
	for (var i = 0; i < array_length(bits); i++) {
		var b = bits[i];
		fd_rect(floor(b.x), TOP + floor(b.y), b.wide, b.wide > 1 ? 2 : 1, b.color, 1);
	}
}

function fd_draw_game() {
	var g = G;
	if (g.intro < INTRO) {
		fd_draw_intro();
		if (g.paused) { if (g.resuming > 0) fd_draw_count(); else fd_draw_pause(); }
		return;
	}
	if (is_struct(g.shake)) {
		global.sx = random(1) < 0.5 ? -g.shake.size : g.shake.size;
		global.sy = random(1) < 0.5 ? -g.shake.size : g.shake.size;
	}
	fd_background(g.sky, 0, (g.first + floor(g.points / SKY_EVERY)) mod SKIES, g.skyFade / 120);

	if (is_struct(g.rise)) {
		fd_draw_rise();
		if (g.paused) { if (g.resuming > 0) fd_draw_count(); else fd_draw_pause(); }
		return;
	}
	if (!g.dead && !(g.safe > 0 && global.frame mod 8 < 4)) fd_draw_duck();
	for (var i = 0; i < array_length(g.trunks); i++) {
		var t = g.trunks[i];
		fd_trunk_up(t.x, t.y);
		fd_trunk_down(t.x, t.y + 246 + t.gap);
		var mid = TOP + t.y + 246 + t.gap / 2;
		if (t.nest > 0) fd_draw("nest", t.nest - 1, t.x - 14, TOP + t.y + 246 + t.gap - 13);
		if (t.crown) fd_draw("new_record", 0, t.x - 9, mid - 7);
	}
	if (g.dead) fd_draw_duck(); // cai à frente do tronco
	for (var i = 0; i < array_length(g.coins); i++) fd_draw("coin", g.coins[i].f, g.coins[i].x - 13, TOP + g.coins[i].y - 13);
	for (var i = 0; i < array_length(g.items); i++) {
		var it = g.items[i];
		var a = fd_art(it.name);
		fd_draw(it.name, 0, it.x - a.w / 2, TOP + it.y - a.h / 2);
	}
	var crow = g.sky == NIGHT ? "crow_night" : "crow";
	var wings = [0, 1, 2, 1];
	for (var i = 0; i < array_length(g.crows); i++) fd_draw(crow, wings[floor(g.crows[i].t) mod 4], g.crows[i].x - 21, TOP + g.crows[i].y - 22);
	fd_draw_bits(g.bits);
	// Moedas ganhas de uma vez, a subir
	for (var i = 0; i < array_length(g.notes); i++) {
		var n = g.notes[i];
		var nx = fd_round(max(4, n.x - 8));
		var ny = TOP + fd_round(n.y);
		fd_draw("plus", 0, nx, ny + 2);
		fd_number("numbers2", n.coins, nx + 11.5, ny, 1);
	}
	global.sx = 0;
	global.sy = 0;
	if (g.flash > 0) fd_rect(0, 0, W, VIEW_H, c_white, g.flash / 10);

	if (g.fin > 0) { fd_draw_end(g); return; }
	fd_points_board();
	fd_power_board();
	// O que se acabou de apanhar, por palavras
	if (is_struct(g.label)) fd_draw(g.label.name, 0, fd_round((W - fd_art(g.label.name).w) / 2), SAFE + 48 - max(0, g.label.left - 74));
	if (is_struct(g.coinBoard)) {
		var by = VIEW_H - g.coinBoard.up;
		fd_sign("coin", SV.coins, 8, by + 15);
	}
	if (!g.paused) {
		fd_button("pause", 0);
		// Vindo do menu, a contagem passa com o pato já a voar
		if (g.wait > 0 && g.slid > 0) fd_draw("count", clamp(ceil(g.wait / COUNT) - 1, 0, 2), W / 2 - 15, fd_pause_top());
	}
	else if (g.resuming > 0) fd_draw_count();
	else fd_draw_pause();
}

function fd_pause_top() {
	return TOP + 130;
}

function fd_end_top() {
	return TOP + 110;
}

// O quadro do fim cai de cima, passa um pouco do sítio e volta
function fd_draw_end(g) {
	var k = min(1, g.fin / LANDED) - 1;
	var drop = fd_round((2.4 * k * k * k + 1.4 * k * k) * 260);
	fd_rect(0, 0, W, VIEW_H, make_color_rgb(12, 46, 68), min(0.55, g.fin / 40));
	fd_draw_board(g, drop);

	// O pato de patas para o ar em cima do quadro, com estrelas à roda
	var duck = global.ducks[SV.skin];
	var a = fd_art(duck.sprite);
	// Assenta no que tiver mais alto: a cabeça ou o chapéu
	var hat = duck.crown - (a.oy - 13);
	var py = fd_end_top() + drop;
	var fx = W / 2 - 1;
	var fy = fd_snap(py + 1 + LIE_DOWN + duck.crown) - a.oy;
	draw_sprite_ext(a.spr, 0, fx, fy, 1, -1, LIE_TILT, c_white, 1);
	// Os olhos em cruz, inclinados com ele
	var ex = 4.5 * dcos(LIE_TILT) + 7.5 * dsin(LIE_TILT);
	var ey = 7.5 * dcos(LIE_TILT) - 4.5 * dsin(LIE_TILT);
	var cross = [[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]];
	for (var i = 0; i < 5; i++) fd_rect(fx + fd_round(ex - 1.5) + cross[i][0], fy + fd_round(ey - 1.5) + cross[i][1], 1, 1, fd_rgb(0x131313), 1);
	for (var i = 0; i < 3; i++) {
		var turn = g.fin / 16 + i * pi * 2 / 3;
		fd_draw("star", 0, fd_round(fx + cos(turn) * 19), fd_round(py - 9 + hat + sin(turn) * 4));
	}
}

// Um encaixe cavado no quadro
function fd_draw_slot(dx, dy, w, h) {
	fd_rect(dx, dy, w, h, fd_rgb(0x131313), 1);
	fd_rect(dx + 1, dy + 1, w - 2, h - 2, fd_rgb(0x0c2e44), 1);
}

function fd_draw_board(g, drop) {
	var px = 16;
	var py = fd_end_top() + drop;
	fd_frame(px, py, 184, END_H);
	fd_draw("end_title", 0, fd_round((W - fd_art("end_title").w) / 2), py + 12);

	fd_draw_slot(px + 16, py + 36, 38, 54);
	for (var i = 0; i < 34; i++) {
		fd_rect(px + 64 + i * 3, py + 56, 2, 1, fd_rgb(0x0c2e44), 1);
		fd_rect(px + 64 + i * 3, py + 74, 2, 1, fd_rgb(0x0c2e44), 1);
	}
	var right = px + 166;
	fd_draw("label_points", 0, px + 64, py + 42);
	var points = fd_count_up(g, 0);
	fd_number("numbers", points, right - (fd_digits(points) * 12 - 1) / 2, py + 35, 1);
	fd_draw("label_record", 0, px + 64, py + 61);
	fd_number_ending(SV.record, right, py + 59);
	if (g.points > g.oldRecord && g.fin > LANDED + 45) fd_draw("new_record", 0, right - fd_digits(SV.record) * 8 - 21, py + 57);
	fd_draw("label_coins", 0, px + 64, py + 80);
	fd_number_ending(g.earned, right, py + 78);

	fd_draw("medal_empty", 0, px + 23, py + 47);
	var medal = fd_medal_for(g.points);
	var since = g.fin - MEDAL_AT;
	if (medal >= 0 && since >= 0) {
		fd_draw("medal", medal, px + 23, py + 47 - max(0, 8 - since * 2));
		// Um brilho que passa de vez em quando
		var shine = since mod 110;
		if (shine < 12) {
			var r = (shine < 3 || shine > 8) ? 1 : 2;
			fd_rect(px + 29 - r, py + 63, r * 2 + 1, 1, c_white, 1);
			fd_rect(px + 29, py + 63 - r, 1, r * 2 + 1, c_white, 1);
		}
	}
	for (var i = 0; i < 50; i++) fd_rect(px + 17 + i * 3, py + 97, 2, 1, fd_rgb(0x0c2e44), 1);
	fd_draw_goal(g, py + 101);

	fd_button("home", drop);
	fd_button("again", drop);
	fd_button("shop", drop);
}

// O que falta para o que está mais perto: o desenho e a frase, ao centro
function fd_draw_goal(g, dy) {
	var goal = fd_goal(g);
	var left = goal.need - goal.have;
	var one = left == 1;
	var words = goal.kind == "buy" ? "goal_buy" : (goal.kind == "all" ? "goal_all" : (one ? "goal_missing_one" : "goal_missing"));
	var unit = (goal.kind == "duck" ? "goal_coin" : "goal_point") + (one ? "" : "s");
	var number = fd_digits(left) * 8 - 1;
	var wide = fd_art(words).w;
	if (goal.have < goal.need) wide += 4 + number + 4 + fd_art(unit).w;

	var icon = goal.kind == "medal" ? 24 : (goal.kind == "duck" || goal.kind == "buy" ? 32 : fd_art("new_record").w);
	var dx = fd_round((W - icon - 8 - wide) / 2);
	if (goal.kind == "medal") fd_draw("medal", goal.n, dx, dy);
	else if (goal.kind == "duck" || goal.kind == "buy") fd_duck(goal.n, 0, dx + 16, dy + 19, 1, 0);
	else fd_draw("new_record", 0, dx, dy + 16 - floor(fd_art("new_record").h / 2));

	dx += icon + 8;
	fd_draw(words, 0, dx, dy + 13);
	if (goal.have >= goal.need) return;
	dx += fd_art(words).w + 4;
	fd_number_ending(left, dx + number, dy + 11);
	fd_draw(unit, 0, dx + number + 4, dy + 13);
}

// Jogar outra vez: o quadro cai com o empurrão do pato, os troncos velhos abrem caminho e ele voa para o seu sítio
function fd_draw_rise() {
	var r = G.rise;
	var old = r.old;
	var t = r.t / RISE;
	var apart = fd_round(t * t * VIEW_H * 0.9);
	for (var i = 0; i < array_length(old.trunks); i++) {
		var tr = old.trunks[i];
		var low = tr.y + 246 + tr.gap;
		fd_trunk_up(tr.x, tr.y - apart);
		fd_trunk_down(tr.x, low + apart);
		if (tr.nest > 0) fd_draw("nest", tr.nest - 1, tr.x - 14, TOP + low - 13 + apart);
	}
	var wings = [0, 1, 2, 1];
	for (var i = 0; i < array_length(old.crows); i++) fd_draw(old.sky == NIGHT ? "crow_night" : "crow", wings[floor(old.crows[i].t) mod 4], old.crows[i].x - 21, TOP + old.crows[i].y - 22);
	for (var i = 0; i < array_length(old.coins); i++) fd_draw("coin", old.coins[i].f, old.coins[i].x - 13, TOP + old.coins[i].y - 13 + apart);
	for (var i = 0; i < array_length(old.items); i++) {
		var it = old.items[i];
		fd_draw(it.name, 0, it.x - fd_art(it.name).w / 2, TOP + it.y - fd_art(it.name).h / 2 + apart);
	}
	fd_rect(0, 0, W, VIEW_H, make_color_rgb(12, 46, 68), 0.55 * (1 - t));
	fd_draw_board(old, fd_round(t * t * VIEW_H));
	fd_draw_bits(G.bits);

	// O salto: vira-se no ar, passa por cima do quadro e plana até ao sítio de jogar
	var duck = global.ducks[SV.skin];
	var from = fd_end_top() - TOP + 1 + LIE_DOWN + duck.crown;
	var k = t * (2 - t);
	k = lerp(k, t * t * (3 - 2 * t), 0.5);
	var i0 = 1 - k;
	var cx = i0 * i0 * i0 * (W / 2 - 1) + 3 * i0 * i0 * k * 124 + 3 * i0 * k * k * 44 + k * k * k * DUCK_X;
	var cy = i0 * i0 * i0 * from + 3 * i0 * i0 * k * 40 + 3 * i0 * k * k * 110 + k * k * k * 200;
	if (r.t < 10) {
		var a = fd_art(duck.sprite);
		var flip = r.t < 5 ? -1 + r.t * 0.17 : 0.15 + (r.t - 5) * 0.17;
		// A linha de origem do desenho passa de um lado para o outro enquanto ele se vira
		draw_sprite_ext(a.spr, 0, fd_snap(cx), fd_snap(TOP + cy - a.oy * (10 - r.t) / 10), 1, flip, LIE_TILT * (1 - r.t / 10), c_white, 1);
	} else fd_duck(SV.skin, G.wing, cx, TOP + cy + sin(global.frame / 8) * 2 * t, 1, 12 * sin(t * pi));
	var come = -60 * (1 - max(0, t * 2 - 1));
	fd_points_board(come);
	if (!G.paused) fd_draw("button_pause", 0, fd_button_at("pause")[0], fd_button_at("pause")[1] + come);
}

// A contagem ao voltar da pausa: só o número, sem tabuleta
function fd_draw_count() {
	fd_draw("count", max(0, ceil(G.resuming / COUNT) - 1), W / 2 - 15, fd_pause_top());
}

function fd_draw_pause() {
	var py = fd_pause_top();
	fd_rect(0, 0, W, VIEW_H, make_color_rgb(12, 46, 68), 0.55);
	fd_frame(48, py, 120, 50);
	fd_draw("pause_title", 0, fd_round((W - fd_art("pause_title").w) / 2), py + 17);
	fd_button("leave", 0);
	fd_button("resume", 0);
	fd_button("mute", 0);
}

function fd_draw_transition() {
	var a = fd_art("transition");
	for (var i = 0; i * 48 < W; i++) {
		var f = clamp(floor(global.transition.sub - i), 0, a.n - 1);
		for (var dy = 0; dy < VIEW_H; dy += 64) draw_sprite_ext(a.spr, f, i * 48, dy, 0.2, 0.2, 0, c_white, 1);
	}
}

// Pinta o ecrã atual na tela do jogo
function fd_paint() {
	if (!surface_exists(global.surf)) global.surf = surface_create(W * global.k, VIEW_H * global.k);
	surface_set_target(global.surf);
	draw_clear(c_black);
	matrix_set(matrix_world, matrix_build(0, 0, 0, 0, 0, 0, global.k, global.k, 1));
	if (global.screen == "home") fd_draw_home();
	else if (global.screen == "game") fd_draw_game();
	else fd_draw_shop();
	if (is_struct(global.transition)) fd_draw_transition();
	matrix_set(matrix_world, matrix_build_identity());
	surface_reset_target();
}

// Põe a tela na janela, ao centro
function fd_render() {
	fd_paint();
	draw_clear(c_black);
	gpu_set_blendenable(false);
	draw_surface_stretched(global.surf, global.ox, global.oy, W * global.css, VIEW_H * global.css);
	gpu_set_blendenable(true);
}
