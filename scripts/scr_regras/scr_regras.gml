// As regras: o que acontece em cada passo, em cada ecrã.

// A velocidade sobe depressa ao princípio e abranda até um máximo
function fd_speed_at(points) {
	return 2 + 2.4 * (1 - exp(-points / 45));
}

// Altura da abertura seguinte. O salto nunca é maior do que dá para fazer desde que o tronco
// se vê, com um quarto de segundo para reagir: perde-se por falhar, não por azar.
function fd_next_gap(from, pace, sways) {
	var time = min((W - 30) / pace, 90 - 24 / pace) - 15;
	var slack = 12 - (sways ? 12 : 0);
	var low = max(sways ? -162 : -176, from - 1.7 * time - slack);
	var high = min(sways ? -14 : 0, from + 0.08 * time * time + slack);
	return low + fd_random() * (high - low);
}

function fd_new_game() {
	global.screen = "game";
	global.scroll = 0;
	G = {
		y: 200, vsp: 0, grv: 0, angle: 0, wing: -1, sinceFlap: 10, wait: 1,
		playing: false, dead: false, deadFor: 0, paused: false, resuming: 0, back: BACK,
		vel: 2, counter: 0, points: 0, trunks: [], coins: [], bits: [], nextY: 0, nextSway: 0, count: 0, notes: [], label: undefined,
		items: [], crows: [], boost: undefined, shield: false, safe: 0, slow: 1,
		freeze: 0, flash: 0, bump: 0, first: MENU.sky, sky: MENU.sky, skyFade: 0, // começa com o céu do menu
		intro: INTRO, slid: 0, // só quem vem do menu faz o voo do tronco
		rise: undefined, // e só quem joga outra vez levanta voo do quadro do fim
		coinBoard: undefined, shake: undefined, oldRecord: SV.record, earned: 0, fin: 0,
	};
	G.nextY = fd_next_gap(-88, 2, false);
}

// Jogar outra vez: o pato levanta-se do quadro e a partida nova começa ali mesmo
function fd_again() {
	if (!fd_is_over() || is_struct(global.transition)) return;
	var old = G;
	var scroll = global.scroll;
	fd_new_game();
	global.scroll = scroll;
	G.rise = { t: 0, old: old };
	G.sky = old.sky; // e daí volta aos poucos ao céu do menu
	G.vel = 0;
	G.wait = 30;
	fd_burst(W / 2, fd_end_top() - TOP - 6, 9, global.ducks[SV.skin].feathers, 1.6, 0.015);
	fd_sound("flap");
}

function fd_step_rise() {
	var g = G;
	var r = g.rise;
	r.t++;
	var t = r.t / RISE;
	g.vel = 2 * t * t * (3 - 2 * t);
	if (g.wing < 0) g.wing = 0;
	// O que sobrou da partida anterior sai de cena
	for (var i = 0; i < array_length(r.old.trunks); i++) r.old.trunks[i].x -= g.vel;
	for (var i = 0; i < array_length(r.old.crows); i++) { r.old.crows[i].x -= 4; r.old.crows[i].t += 0.16; }
	if (r.t == 22) fd_sound("flap");
	if (r.t >= RISE) g.rise = undefined;
}

// Muda de ecrã com a cortina a passar
function fd_go_to(next) {
	if (!is_struct(global.transition)) global.transition = { sub: 0, out: true, next: next };
}

function fd_go_home() {
	global.screen = "home";
	global.scroll = 0;
	global.frame = 0;
	global.chirp = 60;
	fd_new_menu();
}

function fd_step() {
	global.frame++;
	// O botão afunda-se durante um instante antes de fazer o que faz, mesmo num toque muito rápido
	var p = global.pending;
	if (is_struct(p)) {
		p.left--;
		if (p.left <= 0) {
			global.pending = undefined;
			if (fd_button_on(p.name) && !is_struct(global.transition)) fd_button_run(p.name);
		}
	}
	var t = global.transition;
	if (is_struct(t)) {
		var last = fd_art("transition").n + W / 48;
		t.sub += t.out ? 0.75 : -0.75;
		if (t.out && t.sub >= last) {
			t.out = false;
			var next = t.next;
			next();
		} else if (!t.out && t.sub < 0) global.transition = undefined;
	}
	// À noite ouvem-se grilos, a espaços desiguais
	if (global.screen == "game" ? (G.sky == NIGHT && !G.paused) : MENU.sky == NIGHT) {
		global.chirp--;
		if (global.chirp <= 0) { fd_sound("cricket"); global.chirp = 70 + (global.frame * 7) mod 90; }
	}
	if (global.screen == "game") fd_step_game();
	else if (global.screen == "home") fd_step_menu();
	else fd_step_shop();
}

function fd_start() {
	G.wait = 0;
	G.grv = 0.2;
	G.playing = true;
}

function fd_flap() {
	var g = G;
	if (g.dead || g.sinceFlap < 10 || g.intro < INTRO || is_struct(g.rise)) return;
	if (!g.playing) fd_start();
	g.sinceFlap = 0;
	g.vsp = -3.5;
	g.wing = 0;
	fd_sound("flap");
}

// Um corvo; à tarde, com a partida já adiantada, vêm dois, o segundo atrás e um pouco mais afastado
function fd_crow_in(g, cx, cy, side) {
	var beat = fd_random() * 6;
	array_push(g.crows, { x: cx, by: cy, y: cy, t: beat, heard: false });
	if (g.sky == DUSK && g.points >= LATE_FROM) array_push(g.crows, { x: cx + 40, by: cy + side * 14, y: cy + side * 14, t: beat + 2, heard: true });
}

function fd_touches(l, r, t, b, cx, cy, reach) {
	return r > cx - reach && l < cx + reach && b > cy - reach && t < cy + reach;
}

function fd_step_game() {
	var g = G;
	if (g.paused) {
		// A contagem só anda com a cortina já aberta
		if (g.resuming > 0 && !is_struct(global.transition)) {
			var was = g.resuming;
			g.resuming--;
			if (was mod COUNT == 1) {
				if (g.resuming > 0) fd_sound("tap");
				else { g.paused = false; g.back = 0; }
			}
		}
		return;
	}
	if (g.freeze > 0) { g.freeze--; return; }
	// Depois da pausa o tempo volta aos poucos, para o pato e para tudo o resto por igual
	if (g.back < BACK) g.back++;
	var ease = g.back / BACK;
	var pace = g.dead ? 1 : 0.2 + 0.8 * ease * ease * (3 - 2 * ease);
	if (g.flash > 0) g.flash--;
	if (g.bump > 0) g.bump--;
	var sky = (g.first + floor(g.points / SKY_EVERY)) mod SKIES;
	if (sky != g.sky) {
		g.skyFade += g.dead ? 2 : 1; // acaba de mudar antes de se poder jogar outra vez
		if (g.skyFade >= 120) { g.sky = sky; g.skyFade = 0; }
	}
	fd_step_bits(g.bits);
	for (var i = array_length(g.notes) - 1; i >= 0; i--) {
		var n = g.notes[i];
		n.y -= 0.3; n.life--;
		if (n.life <= 0) array_delete(g.notes, i, 1);
	}
	if (is_struct(g.label)) {
		g.label.left--;
		if (g.label.left <= 0) g.label = undefined;
	}
	if (g.wait > 0 && g.wing < 0) g.wing = 0; // a voar enquanto espera
	if (g.intro < INTRO) fd_step_intro();
	else if (is_struct(g.rise)) fd_step_rise();
	else if (g.wait > 0) {
		g.wait--;
		if (g.slid > 0 && g.wait > 0 && g.wait mod COUNT == 0) fd_sound("tap");
		if (g.wait == 0) fd_start();
	}

	// Pato
	g.vsp += g.grv * pace;
	if (g.playing || g.dead) g.angle = max(g.dead ? -80 : -10, min(15, g.angle + (g.dead ? -4 : (g.vsp <= 0 ? 2 : -2)) * pace));
	g.y = max(15 - TOP, min(g.dead ? 900 : H, g.y + g.vsp * pace)); // morto, cai para fora do ecrã
	if (g.y <= 15 - TOP && g.vsp < 0) g.vsp = 0;
	g.sinceFlap++;
	if (g.wing >= 0) {
		g.wing += 1 / 3;
		if (g.wing > 9) g.wing = -1;
	}

	if (g.playing) {
		if (is_struct(g.boost)) {
			g.boost.left -= pace;
			if (g.boost.left <= 0) g.boost = undefined;
		}
		if (g.safe > 0) g.safe = max(0, g.safe - pace);
		g.slow = lerp(g.slow, (is_struct(g.boost) && g.boost.name == "hourglass") ? 0.6 : 1, 0.08);
		var full = fd_speed_at(g.points);
		g.vel = full * g.slow * pace;
		g.counter += g.slow * pace;
		if (g.counter >= 90) {
			g.counter = 0;
			var ty = g.nextY;
			var sway = g.nextSway;
			var tx = W + 48;
			var gap = GAP + max(0, EASY_GAP - 2 * g.count);
			// A coroa marca o tronco que bate o recorde
			g.count++;
			var crown = g.count == SV.record + 1 && SV.record > 0;
			var trunk = { x: tx, y: ty, gap: gap, by: ty, sway: sway, t: fd_random() * 6, crown: crown, scored: false, nest: 0 };
			array_push(g.trunks, trunk);
			g.nextSway = (g.points >= SWAY_FROM && fd_random() < 0.3) ? 12 : 0;
			g.nextY = fd_next_gap(ty, full, sway > 0 || g.nextSway > 0);
			// Uma moeda na abertura, ou um ninho com um ovo
			var extra = fd_random();
			if (!crown && sway == 0 && extra > 0.8) array_push(g.coins, { x: tx, y: ty + 278, f: 0 });
			else if (extra < 0.14) trunk.nest = 1;
			// Entre este tronco e o seguinte: um corvo, um poder ou moedas, nunca juntos
			var between = fd_random();
			var hx = tx + 45 * full;
			var hy = (ty + g.nextY) / 2 + 278;
			if (between < 0.16 && g.points >= CROW_FROM) {
				var side = hy > 250 ? -1 : (hy < 130 ? 1 : (fd_random() < 0.5 ? -1 : 1));
				fd_crow_in(g, hx, hy + side * 52, side);
			} else if (between >= 0.16 && between < 0.28 && g.points >= 3) {
				var names = [];
				for (var i = 0; i < array_length(global.power_names); i++) {
					if (global.power_names[i] != "bubble_small" || !g.shield) array_push(names, global.power_names[i]);
				}
				array_push(g.items, { x: hx, y: hy, by: hy, name: names[floor(fd_random() * array_length(names))], taken: false });
			} else if (between >= 0.28 && between < 0.5) {
				// Uma fila de moedas que mostra o caminho até à abertura seguinte
				var steps = [0.3, 0.5, 0.7];
				for (var i = 0; i < 3; i++) {
					var k = steps[i];
					array_push(g.coins, { x: tx + 90 * full * k, y: lerp(ty, g.nextY, k * k * (3 - 2 * k)) + 278, f: 0 });
				}
			}
		}
	} else if (g.dead) g.vel = lerp(g.vel, 0, 0.1);

	if (g.intro >= INTRO) global.scroll += g.vel / 2;

	// Caixa de colisão do pato
	var bl = DUCK_X - 9, br = DUCK_X + 10, bt = g.y - 8, bb = g.y + 10;
	for (var i = 0; i < array_length(g.trunks); i++) {
		var tr = g.trunks[i];
		tr.x -= g.vel;
		if (tr.sway != 0 && !g.dead) {
			tr.t += 0.03 * g.slow * pace;
			tr.y = tr.by + sin(tr.t) * tr.sway;
		}
		var gapTop = tr.y + 246;
		var mid = gapTop + tr.gap / 2;
		if (g.dead) continue;
		if (br > tr.x - 13 && bl < tr.x + 12 && (bt < gapTop - 1 || bb > gapTop + tr.gap)) {
			if (g.safe <= 0) fd_hurt();
			continue;
		}
		if (!tr.scored && br >= tr.x + 24) {
			tr.scored = true;
			g.points++;
			g.bump = 8;
			fd_sound("point");
		}
		if (tr.nest == 1 && fd_touches(bl, br, bt - 4, bb, tr.x, gapTop + tr.gap - 8, 7)) {
			tr.nest = 2;
			fd_earn(3, tr.x, gapTop + tr.gap - 8, [0xf6ca9f, 0xf9e6cf, 0xffffff]);
		}
		if (tr.crown && fd_touches(bl, br, bt, bb, tr.x, mid, 9)) {
			tr.crown = false;
			fd_burst(tr.x, mid, 10, [0xffc825, 0xffeb57, 0xea323c], 1.6, 0.05);
		}
	}
	var magnet = !g.dead && is_struct(g.boost) && g.boost.name == "magnet";
	for (var i = 0; i < array_length(g.coins); i++) {
		var c = g.coins[i];
		c.x -= g.vel;
		if (magnet && c.f == 0) {
			var dx = DUCK_X - c.x;
			var dy = g.y - c.y;
			var d = sqrt(dx * dx + dy * dy);
			if (d < 110 && d > 1) { c.x += dx / d * 4.5; c.y += dy / d * 4.5; }
		}
		if (c.f > 0) c.f += 0.4;
		else if (!g.dead && fd_touches(bl, br, bt, bb, c.x, c.y, 13)) {
			c.f = 0.4;
			fd_earn(1, c.x, c.y, [0xffc825, 0xffeb57, 0xffffff]);
		}
	}
	for (var i = array_length(g.coins) - 1; i >= 0; i--) {
		if (!(g.coins[i].x > -20 && g.coins[i].f <= 8)) array_delete(g.coins, i, 1);
	}

	for (var i = 0; i < array_length(g.items); i++) {
		var it = g.items[i];
		it.x -= g.vel;
		it.y = it.by + sin(global.frame / 14) * 4;
		if (g.dead || !fd_touches(bl, br, bt, bb, it.x, it.y, 11)) continue;
		it.taken = true;
		if (it.name == "bubble_small") g.shield = true;
		else g.boost = { name: it.name, left: global.powers[$ it.name], total: global.powers[$ it.name] };
		fd_sound("power");
		g.label = { name: "name_" + it.name, left: 80 };
		fd_burst(it.x, it.y, 10, [0xffffff, 0x94fdff, 0xffeb57], 1.6, 0.03);
	}
	for (var i = array_length(g.items) - 1; i >= 0; i--) {
		if (!(g.items[i].x > -20 && !g.items[i].taken)) array_delete(g.items, i, 1);
	}

	for (var i = 0; i < array_length(g.crows); i++) {
		var cr = g.crows[i];
		cr.x -= g.vel + (g.dead ? 1.5 : 0.35 * g.slow * pace);
		cr.t += 0.16 * g.slow * pace;
		cr.y = cr.by + sin(cr.t / 3) * 7;
		if (!cr.heard && cr.x < W) { cr.heard = true; fd_sound("caw"); }
		if (!g.dead && g.safe <= 0 && br > cr.x - 13 && bl < cr.x + 11 && bb > cr.y - 5 && bt < cr.y + 7) fd_hurt();
	}
	for (var i = array_length(g.crows) - 1; i >= 0; i--) {
		if (!(g.crows[i].x > -30)) array_delete(g.crows, i, 1);
	}
	for (var i = array_length(g.trunks) - 1; i >= 0; i--) {
		if (!(g.trunks[i].x > -48)) array_delete(g.trunks, i, 1);
	}

	// Tabuleta das moedas: sobe quando se ganha, espera e volta a descer
	var board = g.coinBoard;
	if (is_struct(board)) {
		if (board.wait > 0) {
			board.up = min(48, board.up + 3);
			if (board.up == 48) board.wait--;
		} else {
			board.up -= 3;
			if (board.up <= 0) g.coinBoard = undefined;
		}
	}
	if (g.dead) {
		g.deadFor++;
		if (g.deadFor > 45) {
			g.fin++;
			var shown = fd_count_up(g, 0);
			if (shown > 0 && shown != fd_count_up(g, -1) && shown mod ceil(g.points / 12) == 0) fd_sound("tap");
			if (g.fin == MEDAL_AT && fd_medal_for(g.points) >= 0) fd_sound("medal");
		}
	}

	var s = g.shake;
	if (is_struct(s)) {
		s.time--;
		if (s.time <= 0) {
			s.size -= 0.2;
			if (s.size <= 0) g.shake = undefined;
		}
	}
}

// Moedas ganhas, a dobrar com a pena dourada
function fd_earn(n, cx, cy, colors) {
	var g = G;
	if (is_struct(g.boost) && g.boost.name == "feather") n *= 2;
	SV.coins = min(MAX_COINS, SV.coins + n);
	g.earned += n;
	fd_store();
	fd_sound("coin");
	if (n > 1) array_push(g.notes, { coins: n, x: cx, y: cy - 16, life: 50 });
	fd_burst(cx, cy, 6 * min(n, 3), colors, 1.3, 0.03);
	g.coinBoard = { up: is_struct(g.coinBoard) ? g.coinBoard.up : 0, wait: 60 };
}

// Um choque: a bolha rebenta e dá um segundo para sair dali; sem ela, acaba a partida
function fd_hurt() {
	var g = G;
	if (!g.shield) { fd_die(); return; }
	g.shield = false;
	g.safe = 60;
	fd_sound("pop");
	fd_burst(DUCK_X, g.y, 16, [0xffffff, 0x94fdff, 0xc7cfdd], 2.2, 0.03);
}

function fd_step_bits(bits) {
	for (var i = array_length(bits) - 1; i >= 0; i--) {
		var b = bits[i];
		b.x += b.vx; b.y += b.vy; b.vy += b.grv; b.vx *= 0.97; b.life--;
		if (b.life <= 0) array_delete(bits, i, 1);
	}
}

// Pontinhos que saltam: penas, brilhos das moedas e da coroa
function fd_burst(cx, cy, n, colors, pace, grv, bits = G.bits) {
	for (var i = 0; i < n; i++) {
		var a = (i + fd_random()) / n * pi * 2;
		var v = pace * (0.5 + fd_random() * 0.5);
		array_push(bits, {
			x: cx, y: cy, vx: cos(a) * v, vy: sin(a) * v, grv: grv, life: 20 + fd_random() * 20,
			color: fd_rgb(colors[i mod array_length(colors)]), wide: grv < 0.02 ? 3 : 1,
		});
	}
}

function fd_die() {
	var g = G;
	g.dead = true;
	g.playing = false;
	g.grv = 0.2;
	g.shake = { time: 30, size: 2.5 };
	if (g.points > SV.record) SV.record = g.points;
	fd_store();
	g.freeze = 5;
	g.flash = 6;
	g.vsp = -2.5;
	fd_burst(DUCK_X, g.y, 14, global.ducks[SV.skin].feathers, 2, 0.015);
	fd_sound("hit");
	fd_sound("quack");
}

// Tela do fim: o quadro cai, os pontos contam até ao total e só depois aparece a medalha
function fd_medal_for(points) {
	var medal = -1;
	for (var i = 0; i < array_length(global.medals); i++) if (points >= global.medals[i]) medal++;
	return medal;
}

function fd_count_up(g, ago) {
	return fd_round(g.points * clamp((g.fin + ago - LANDED) / 45, 0, 1));
}

// O que está mais perto de se conseguir: a medalha seguinte, o recorde ou um pato da loja.
// have de need; left é o que falta, em pontos ou em moedas.
function fd_goal(g) {
	var best = { kind: "all", n: 0, have: 1, need: 1 };
	var list = [];
	var medal = fd_medal_for(g.points) + 1;
	if (medal < array_length(global.medals)) array_push(list, { kind: "medal", n: medal, have: g.points, need: global.medals[medal] });
	if (g.oldRecord > 0 && g.points <= g.oldRecord) array_push(list, { kind: "record", n: 0, have: g.points, need: g.oldRecord + 1 });
	for (var i = 0; i < array_length(global.shelf); i++) {
		var n = global.shelf[i];
		var price = global.ducks[n].price;
		if (fd_owned(n)) continue;
		// Um pato que passou a dar para comprar nesta partida passa à frente de tudo
		if (SV.coins >= price && SV.coins - g.earned < price) return { kind: "buy", n: n, have: 1, need: 1 };
		if (SV.coins < price) { array_push(list, { kind: "duck", n: n, have: SV.coins, need: price }); break; }
	}
	for (var i = 0; i < array_length(list); i++) {
		if (best.kind == "all" || list[i].have / list[i].need > best.have / best.need) best = list[i];
	}
	return best;
}

function fd_on_break() {
	return global.screen == "game" && G.paused && G.resuming <= 0;
}

function fd_pause() {
	G.paused = true;
	G.resuming = 0;
}

// Antes de voltar ao voo há uma contagem, para dar tempo de pôr o dedo no sítio
function fd_resume() {
	if (!fd_on_break()) return;
	G.resuming = COUNT * 3;
	fd_sound("tap");
}

function fd_is_over() {
	return G.dead && G.fin >= LANDED;
}

function fd_toggle_sound() {
	SV.sound = !SV.sound;
	fd_store();
	fd_sound("tap");
}

// Sair da partida para o início; o recorde fica guardado
function fd_leave() {
	if (global.screen == "game" && G.points > SV.record) { SV.record = G.points; fd_store(); }
	fd_go_to(fd_go_home);
}

// Botão "voltar". Devolve false quando já não há para onde voltar.
function fd_back() {
	if (global.screen == "home") return false;
	// A meio de uma partida, o primeiro "voltar" só pausa
	if (global.screen == "game" && !G.dead && !fd_on_break()) fd_pause();
	else fd_leave();
	return true;
}
