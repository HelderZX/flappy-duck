// A loja: o pato à vista em cima do tronco e, em baixo, todos os patos por ordem de preço.

#macro COLUMNS 3
#macro CELL_W 64
#macro CELL_H 40

function fd_open_shop() {
	global.screen = "shop";
	global.scroll = MENU_X;
	var place = 0;
	for (var i = 0; i < array_length(global.shelf); i++) if (global.shelf[i] == SV.skin) place = i;
	SHOP = { place: place, hop: 0, wing: -1, short: 0, bits: [] };
}

function fd_step_shop() {
	var s = SHOP;
	if (s.short > 0) s.short--;
	if (s.hop > 0) s.hop--;
	if (s.wing >= 0) {
		s.wing += 1 / 3;
		if (s.wing > 9) s.wing = -1;
	}
	fd_step_bits(s.bits);
}

// Mostra o pato de um lugar da prateleira
function fd_look(place) {
	if (place == SHOP.place) return;
	SHOP.place = place;
	SHOP.hop = 12;
	SHOP.wing = -1;
	SHOP.short = 0;
	fd_sound("tap");
}

function fd_turn(dir) {
	var places = array_length(global.shelf);
	fd_look((SHOP.place + dir + places) mod places);
}

function fd_buy() {
	var n = fd_shown();
	var owned = fd_owned(n);
	if (owned && SV.skin == n) return;
	if (!owned && SV.coins >= global.ducks[n].price) {
		SV.owned[n] = true;
		SV.coins -= global.ducks[n].price;
		fd_sound("buy");
		fd_burst(W / 2, fd_shop_perch() - 20 - TOP, 24, global.ducks[n].feathers, 2.4, 0.015, SHOP.bits);
	} else if (!owned) {
		SHOP.short = 24;
		fd_sound("no");
		return;
	}
	SV.skin = n;
	if (owned) fd_sound("quack_small");
	SHOP.wing = 0;
	SHOP.hop = 12;
	fd_store();
}

function fd_shop_rows() {
	return ceil(array_length(global.shelf) / COLUMNS);
}

function fd_shop_top() {
	return VIEW_H - 62 - 8 - fd_shop_rows() * CELL_H;
}

// O topo do tronco
function fd_shop_perch() {
	return fd_shop_top() - 34;
}

// O canto de cada lugar; a última fila fica ao centro
function fd_cell_at(i) {
	var row = floor(i / COLUMNS);
	var inside = min(COLUMNS, array_length(global.shelf) - row * COLUMNS);
	return [W / 2 - inside * CELL_W / 2 + (i mod COLUMNS) * CELL_W, fd_shop_top() + 4 + row * CELL_H];
}

function fd_cell_under(px, py) {
	for (var i = 0; i < array_length(global.shelf); i++) {
		var at = fd_cell_at(i);
		if (px >= at[0] && px < at[0] + CELL_W && py >= at[1] && py < at[1] + CELL_H) return i;
	}
	return -1;
}

// Comprar divide a linha com o preço
function fd_buy_x() {
	var n = fd_shown();
	var w = fd_art("button_choose").w;
	return fd_owned(n) ? (W - w) / 2 : fd_round((W - w - 6 - fd_sign_w("coin", global.ducks[n].price)) / 2) + fd_sign_w("coin", global.ducks[n].price) + 6;
}

function fd_draw_shop() {
	var s = SHOP;
	fd_background(MENU.sky, -MENU_Y);
	fd_draw_water(0, TOP + SHORE);

	// O pato visto de perto, no mesmo tronco do menu
	var perch = fd_shop_perch();
	fd_piece("trunk_down", 0, 0, 48, 30, W / 2 - 48, perch, 96, 60);
	var hop = sin(s.hop / 12 * pi) * 7;
	fd_duck(fd_shown(), s.wing < 0 ? 0 : s.wing, W / 2, perch - 20 - hop, 2, 0);
	fd_draw_bits(s.bits);

	fd_frame(8, fd_shop_top(), W - 16, 8 + fd_shop_rows() * CELL_H);
	for (var i = 0; i < array_length(global.shelf); i++) {
		var n = global.shelf[i];
		var at = fd_cell_at(i);
		var seen = i == s.place;
		if (seen) fd_rect(at[0] + 1, at[1] + 1, CELL_W - 2, CELL_H - 2, fd_rgb(0xc7cfdd), 1);
		fd_rect(at[0] + 2, at[1] + 2, CELL_W - 4, CELL_H - 4, fd_rgb(seen ? 0x1e6f7d : 0x0c2e44), 1);
		fd_duck(n, 0, at[0] + CELL_W / 2, at[1] + 23, 1, 0, fd_owned(n) ? c_white : fd_rgb(seen ? 0x9ab0b8 : 0x5a7480));
		if (n == SV.skin) fd_draw("check", 0, at[0] + CELL_W - 14, at[1] + 28);
		else if (!fd_owned(n) && SV.coins >= global.ducks[n].price) fd_draw("coin", 0, at[0] + CELL_W - 23, at[1] + 17);
	}

	fd_button("exit", 0);
	// Sem moedas que cheguem, o saldo abana
	var no = s.short > 0 ? fd_round(sin(s.short * 1.6) * 2) : 0;
	fd_sign("coin", SV.coins, W - 8 - fd_sign_w("coin", SV.coins) + no, SAFE + 8);
	if (!fd_owned(fd_shown())) {
		var price = global.ducks[fd_shown()].price;
		fd_sign("coin", price, fd_buy_x() - 6 - fd_sign_w("coin", price), VIEW_H - 43);
	}
	fd_button("buy", 0);
}
