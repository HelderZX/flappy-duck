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

// Encostado à direita, para ficar sempre junto ao × da moeda
function fd_number_ending(n, right, dy) {
	fd_number("numbers2", n, right - (fd_digits(n) * 8 - 1) / 2, dy, 1);
}

function fd_background(name) {
	var w = fd_art(name).w;
	for (var dx = -(global.scroll mod w); dx < W; dx += w) fd_draw(name, 0, dx, TOP);
	// Acima e abaixo do desenho continua a cor da primeira e da última linha
	var edges = global.edges[$ name];
	fd_rect(0, 0, W, TOP, fd_rgb(edges[0]), global.alpha);
	fd_rect(0, TOP + H, W, VIEW_H, fd_rgb(edges[1]), global.alpha);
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

function fd_record_board(dy) {
	// A trave prolonga-se para cima, até ao topo do ecrã
	for (var e = dy; e > 0; e -= 8) fd_piece("board_record", 0, 0, 216, 8, 0, e - 8, 216, 8);
	fd_draw("board_record", 0, 0, dy);
	fd_number("numbers2", SV.record, 107, dy + 28, 1);
}

// A tabuleta alarga com o número de algarismos
function fd_board_for(n, frames) {
	return frames[min(array_length(frames), fd_digits(n)) - 1];
}

function fd_points_board() {
	var g = G;
	// Os cordões chegam ao topo do ecrã
	fd_piece("board_points", 0, 0, 64, 4, 8, 0, 64, SAFE);
	fd_draw("board_points", fd_board_for(g.points, [0, 6, 12]), 8, SAFE);
	fd_number("numbers", g.points, 40, SAFE + 15 - (g.bump > 4 ? 2 : (g.bump > 0 ? 1 : 0)), 3);
}

// Tabuleta à direita com o poder em uso e o tempo que lhe resta
function fd_power_board() {
	var p = G.boost;
	if (!is_struct(p) || G.dead) return;
	var bx = 76;
	if (p.left < 90 && global.frame mod 16 < 6) return;
	// A tabuleta larga da pontuação, com o verde esticado 16 pixels para baixo: cabe o desenho com folga
	// à volta e, por baixo dele, a barra do tempo
	fd_piece("board_points", 0, 0, 64, 4, bx, 0, 64, SAFE, 6);
	fd_piece("board_points", 0, 0, 64, 23, bx, SAFE, 64, 23, 6);
	fd_piece("board_points", 0, 23, 64, 1, bx, SAFE + 23, 64, 16, 6);
	fd_piece("board_points", 0, 23, 64, 25, bx, SAFE + 39, 64, 25, 6);
	var a = fd_art(p.name);
	fd_draw(p.name, 0, bx + 32 - floor(a.w / 2), SAFE + 15 + floor((25 - a.h) / 2));
	fd_rect(bx + 15, SAFE + 43, 34, 5, fd_rgb(0x131313), 1);
	// O tempo que resta, pintado como os algarismos da pontuação: prata com luz em cima e sombra em baixo
	var left = ceil(32 * p.left / p.total);
	fd_rect(bx + 16, SAFE + 44, left, 1, fd_rgb(0xc7cfdd), 1);
	fd_rect(bx + 16, SAFE + 45, left, 1, fd_rgb(0x92a1b9), 1);
	fd_rect(bx + 16, SAFE + 46, left, 1, fd_rgb(0x657392), 1);
}

function fd_blink(name, dy) {
	global.alpha = abs(((global.frame mod 100) / 50) - 1);
	fd_draw(name, 0, fd_round((W - fd_art(name).w) / 2), dy);
	global.alpha = 1;
}

function fd_button(name, dy) {
	var at = fd_button_at(name);
	var art = fd_button_art(name);
	// O pato já escolhido fica com o botão em baixo
	var sunk = global.held == name || (is_struct(global.pending) && global.pending.name == name) || (art[0] == "choose" && art[1] == 4);
	fd_draw("button_" + art[0], art[1] + (sunk ? 1 : 0), at[0], at[1] + dy);
}

function fd_draw_home() {
	fd_background("wallpaper01");
	fd_trunk_up(192, -176); fd_trunk_up(24, -160); fd_trunk_down(192, 288); fd_trunk_down(24, 320);
	fd_draw("nest", 0, 10, TOP + 320 - 13);
	fd_record_board(SAFE);
	fd_draw("logo", 0, 48, TOP + global.logo.y);
	fd_blink("text_start", TOP + 290);
	fd_button("store", 0);
	fd_button("sound", 0);
	// O número da versão, para se ver logo se o jogo instalado é o último
	var pre = fd_art("label_version").w + 1;
	var wide = pre + string_length(string(VERSION)) * 8 - 1;
	var left = fd_round((W - wide) / 2);
	fd_draw("label_version", 0, left, TOP + H - 12);
	fd_number("numbers2", VERSION, left + pre + (wide - pre) / 2, TOP + H - 12, 1);
}

// Um pato pelo centro do corpo, que é por onde roda e cresce
function fd_duck(n, i, cx, cy, size, angle) {
	var a = fd_art(global.ducks[n].sprite);
	draw_sprite_ext(a.spr, clamp(floor(i), 0, a.n - 1), fd_snap(cx + global.sx), fd_snap(cy + global.sy), size, size, angle, c_white, 1);
}

function fd_draw_duck() {
	var g = G;
	var hover = g.wait > 0 ? sin(global.frame / 8) * 2 : 0;
	fd_duck(SV.skin, g.wing < 0 ? 0 : g.wing, DUCK_X, TOP + g.y + hover, 1, g.angle);
	if (g.shield) fd_draw("bubble", 0, DUCK_X - 21, TOP + g.y + hover - 21);
}

function fd_draw_game() {
	var g = G;
	if (is_struct(g.shake)) {
		global.sx = random(1) < 0.5 ? -g.shake.size : g.shake.size;
		global.sy = random(1) < 0.5 ? -g.shake.size : g.shake.size;
	}
	var skies = global.skies;
	fd_background(skies[g.sky]);
	if (g.skyFade > 0) {
		global.alpha = g.skyFade / 120;
		fd_background(skies[floor(g.points / SKY_EVERY) mod array_length(skies)]);
		global.alpha = 1;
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
	var crow = skies[g.sky] == "sky_night" ? "crow_night" : "crow";
	var wings = [0, 1, 2, 1];
	for (var i = 0; i < array_length(g.crows); i++) fd_draw(crow, wings[floor(g.crows[i].t) mod 4], g.crows[i].x - 21, TOP + g.crows[i].y - 22);
	for (var i = 0; i < array_length(g.bits); i++) {
		var b = g.bits[i];
		fd_rect(floor(b.x), TOP + floor(b.y), b.wide, b.wide > 1 ? 2 : 1, b.color, 1);
	}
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

	if (g.fin > 0) { fd_draw_end(); return; }
	fd_points_board();
	fd_power_board();
	// O que se acabou de apanhar, por palavras
	if (is_struct(g.label)) fd_draw(g.label.name, 0, fd_round((W - fd_art(g.label.name).w) / 2), SAFE + 60 - max(0, g.label.left - 74));
	if (is_struct(g.coinBoard)) {
		var by = VIEW_H - g.coinBoard.up;
		fd_draw("board_coins", fd_board_for(SV.coins, [0, 4, 9, 10]), 6, by);
		fd_number("numbers2", SV.coins, 30, by + 16, 1);
	}
	if (!g.paused) {
		fd_button("pause", 0);
	}
	else if (g.resuming > 0) fd_draw_count();
	else fd_draw_pause();
}

function fd_pause_top() {
	return TOP + 130;
}

function fd_end_top() {
	return TOP + 122;
}

function fd_draw_end() {
	var g = G;
	var panel = fd_art("end_panel");
	var px = (W - panel.w) / 2;
	// Cai de cima, passa um pouco do sítio e volta
	var k = min(1, g.fin / LANDED) - 1;
	var drop = fd_round((2.4 * k * k * k + 1.4 * k * k) * 260);
	var py = fd_end_top() + drop;

	fd_rect(0, 0, W, VIEW_H, make_color_rgb(12, 46, 68), min(0.55, g.fin / 40));
	fd_piece("board_points", 20, 0, 7, 1, px + 24, 0, 7, py);
	fd_piece("board_points", 20, 0, 7, 1, px + panel.w - 31, 0, 7, py);
	fd_draw("end_panel", 0, px, py);

	// O pato de patas para o ar em cima do quadro, com estrelas à roda
	var duck = global.ducks[SV.skin];
	var a = fd_art(duck.sprite);
	// Assenta no que tiver mais alto: a cabeça ou o chapéu
	var hat = duck.crown - (a.oy - 13);
	var fx = W / 2 - 1;
	var fy = fd_snap(py + 2 + duck.crown);
	draw_sprite_ext(a.spr, 0, fx, fy - a.oy, 1, -1, 0, c_white, 1);
	var cross = [[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]];
	for (var i = 0; i < 5; i++) fd_rect(fx + 3 + cross[i][0], fy - (a.oy - 9 + cross[i][1]) - 1, 1, 1, fd_rgb(0x131313), 1);
	for (var i = 0; i < 3; i++) {
		var turn = g.fin / 16 + i * pi * 2 / 3;
		fd_draw("star", 0, fd_round(fx + cos(turn) * 19), fd_round(py - 9 + hat + sin(turn) * 4));
	}

	fd_draw("end_title", 0, fd_round((W - fd_art("end_title").w) / 2), py + 12);

	var right = px + 165;
	fd_draw("label_points", 0, px + 64, py + 42);
	var points = fd_count_up(g.points, 0);
	fd_number("numbers", points, right - (fd_digits(points) * 12 - 1) / 2, py + 35, 1);
	fd_draw("label_record", 0, px + 64, py + 61);
	fd_number_ending(SV.record, right, py + 59);
	if (g.points > g.oldRecord && g.fin > LANDED + 45) fd_draw("new_record", 0, right - fd_digits(SV.record) * 8 - 21, py + 57);
	fd_draw("label_coins", 0, px + 64, py + 80);
	fd_number_ending(g.earned, right, py + 78);

	fd_draw("medal_empty", 0, px + 23, py + 39);
	var medal = fd_medal_for(g.points);
	var since = g.fin - MEDAL_AT;
	if (medal >= 0 && since >= 0) {
		fd_draw("medal", medal, px + 23, py + 39 - max(0, 8 - since * 2));
		// Um brilho que passa de vez em quando
		var shine = since mod 110;
		if (shine < 12) {
			var r = (shine < 3 || shine > 8) ? 1 : 2;
			fd_rect(px + 29 - r, py + 55, r * 2 + 1, 1, c_white, 1);
			fd_rect(px + 29, py + 55 - r, 1, r * 2 + 1, c_white, 1);
		}
	}

	fd_button("home", drop);
	fd_button("again", drop);
	fd_button("shop", drop);
}

// A contagem antes de a partida arrancar e ao voltar da pausa: só o número, sem tabuleta
function fd_draw_count() {
	fd_draw("count", max(0, ceil(G.resuming / G.per) - 1), W / 2 - 15, fd_pause_top());
}

function fd_draw_pause() {
	var panel = fd_art("pause_panel");
	var px = (W - panel.w) / 2;
	var py = fd_pause_top();
	fd_rect(0, 0, W, VIEW_H, make_color_rgb(12, 46, 68), 0.55);
	fd_piece("board_points", 20, 0, 7, 1, px + 24, 0, 7, py);
	fd_piece("board_points", 20, 0, 7, 1, px + panel.w - 31, 0, 7, py);
	fd_draw("pause_panel", 0, px, py);
	fd_draw("pause_title", 0, fd_round((W - fd_art("pause_title").w) / 2), py + 17);
	fd_button("leave", 0);
	fd_button("resume", 0);
	fd_button("mute", 0);
}

function fd_draw_shop() {
	fd_background("wallpaper02");
	var shelf = global.shelf;
	var places = array_length(shelf);
	var mid = fd_shown();
	for (var step = -1; step <= 1; step++) {
		var n = shelf[(SHOP.place + step + places) mod places];
		fd_duck(n, (step == 0 && SHOP.wing >= 0) ? SHOP.wing : 0, 104 + step * 144 + SHOP.dx, TOP + 136, 2, 0);
	}
	// As tábuas do original repetem-se de 18 em 18 pixels, com a junta nas linhas 6 e 7: continuam daí
	for (var dy = TOP + 6 - 18; dy > -18; dy -= 18) fd_piece("wallpaper03", 0, 366, 216, 18, 0, dy, 216, 18);
	for (var dy = TOP + H; dy < VIEW_H; dy += 18) fd_piece("wallpaper03", 0, 366, 216, 18, 0, dy, 216, 18);
	fd_draw("wallpaper03", 0, 0, TOP);

	// Um ponto por pato; o aceso é o que está à vista
	for (var i = 0; i < places; i++) fd_piece("dots", i == SHOP.place ? 0 : 11, 0, 5, 5, 108 - places * 4 + 1 + i * 8, TOP + 202, 5, 5);
	fd_button("exit", 0);
	fd_button("previous", 0);
	fd_button("next", 0);

	// A aba do preço só existe enquanto há preço
	if (!fd_owned(mid)) {
		var price = global.ducks[mid].price;
		var n = fd_digits(price);
		fd_draw("price_tag", n - 1, 59, TOP + 274);
		fd_number_ending(price, 59 + 49 - floor((n * 8 + 21) / 2) + n * 8 - 1, TOP + 282);
	}
	fd_button("buy", 0);

	// Sem moedas que cheguem, o saldo abana
	var no = SHOP.short > 0 ? fd_round(sin(SHOP.short * 1.6) * 2) : 0;
	fd_draw("board_store_coins", fd_digits(SV.coins) - 1, 124, TOP + 26);
	fd_number_ending(SV.coins, 164 + no, TOP + 31);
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
