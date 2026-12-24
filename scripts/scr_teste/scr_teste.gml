// Verificação sem mãos: com a variável de ambiente FD_TEST o jogo joga sozinho uma partida
// sempre igual, guarda uma imagem de cada ecrã na pasta de dados do jogo e fecha.
//   FD_TEST=fotos         imagens de cada ecrã
//   FD_TEST=fotos,alto    o mesmo, num ecrã comprido de telemóvel
//   FD_TEST=maratona      300 partidas seguidas sem desenhar, à procura de erros
// No browser não há variáveis de ambiente nem pasta de dados: o modo vem de um ficheiro teste_modo.txt
// posto ao lado do jogo só para os testes, e as imagens saem pela consola, para o tools/browser.js as guardar.

function fd_test_find() {
	global.test = "";
	if (!global.browser) global.test = environment_get_variable("FD_TEST");
	else if (file_exists("teste_modo.txt")) {
		var file = file_text_open_read("teste_modo.txt");
		global.test = string_trim(file_text_read_string(file));
		file_text_close(file);
	}
}

function fd_test_start() {
	global.t_step = 0;
	global.t_log = "";
	var tall = string_pos("alto", global.test) > 0;
	if (!global.browser) window_set_size(tall ? 360 : 432, tall ? 800 : 768);
	if (string_pos("maratona", global.test) > 0) fd_test_marathon();
}

// Um jogador simples: bate as asas quando fica abaixo da abertura seguinte
function fd_test_play() {
	var g = G;
	var aim = 200;
	for (var i = 0; i < array_length(g.trunks); i++) {
		var t = g.trunks[i];
		if (t.x + 24 > DUCK_X - 9) { aim = t.y + 246 + t.gap - 24; break; }
	}
	if (!g.dead && !g.paused && g.y > aim && g.vsp >= 0) fd_flap();
}

function fd_test_shot(name) {
	fd_paint();
	if (global.browser) {
		var w = surface_get_width(global.surf);
		var h = surface_get_height(global.surf);
		var data = buffer_create(w * h * 4, buffer_fixed, 1);
		buffer_get_surface(data, global.surf, 0);
		show_debug_message("FD_FOTO " + name + " " + string(w) + " " + string(h) + " " + buffer_base64_encode(data, 0, w * h * 4));
		buffer_delete(data);
	} else surface_save(global.surf, "teste_" + name + ".png");
	global.t_log += name + " pontos=" + string(G == undefined ? 0 : G.points) + " moedas=" + string(SV.coins) + "\n";
}

function fd_test_marathon() {
	var best = 0, total = 0, coins = 0;
	for (var run = 0; run < 300; run++) {
		fd_new_game();
		var steps = 0;
		while (!fd_is_over() && steps < 20000) {
			fd_test_play();
			// de vez em quando, uma pausa e o regresso
			if (steps mod 1500 == 700 && !G.dead) { fd_pause(); fd_resume(); }
			fd_step();
			steps++;
		}
		best = max(best, G.points);
		total += G.points;
		coins += G.earned;
	}
	var file = file_text_open_write("teste_maratona.txt");
	file_text_write_string(file, "partidas=300 melhor=" + string(best) + " media=" + string(total / 300) + " moedas=" + string(coins));
	file_text_close(file);
	game_end();
}

// Chamado a cada passo, antes do passo do jogo
function fd_test_step() {
	var n = global.t_step++;
	if (n == 20) {
		// O menu a cada hora do dia, e o pato a levantar voo
		var hours = ["inicio", "inicio_tarde", "inicio_noite", "inicio_manha"];
		for (var k = 0; k < 4; k++) { MENU.sky = k; fd_test_shot(hours[k]); }
		MENU.sky = 0;
		fd_play();
		repeat (30) fd_step();
		fd_test_shot("descolagem");
	}
	if (n == 21) fd_new_game();
	if (n > 21 && global.screen == "game" && n < 100000) {
		fd_test_play();
		if (G.points == 4 && !G.paused && !G.dead && global.t_step < 50000) {
			fd_test_shot("jogo");
			// A tabuleta de cada poder em uso, a meio do tempo
			var powers = ["magnet", "hourglass", "feather"];
			for (var k = 0; k < 3; k++) { G.boost = { name: powers[k], left: 200, total: 400 }; fd_test_shot("poder_" + powers[k]); }
			G.boost = undefined;
			fd_pause();
			fd_test_shot("pausa");
			fd_resume();
			global.t_step = 50000;
		}
		if (n == 50050) fd_test_shot("contagem");
		if (n == 50130) fd_test_shot("regresso");
		if (G.points >= 12 && !G.dead) {
			fd_test_shot("jogo12");
			// A novidade de quem vai longe: dois corvos à tarde
			var was = [G.points, G.first, G.sky, G.crows];
			G.points = 30; G.first = DUSK + SKIES - 2; G.sky = DUSK; G.crows = [];
			fd_crow_in(G, 150, 110, -1);
			fd_test_shot("tarde_corvos");
			// E a noite, com o escudo posto
			G.first = NIGHT + SKIES - 2; G.sky = NIGHT; G.crows = []; G.shield = true;
			fd_test_shot("noite");
			G.shield = false;
			G.points = was[0]; G.first = was[1]; G.sky = was[2]; G.crows = was[3];
			fd_die();
		}
		if (G.dead && G.fin == 140) {
			fd_test_shot("fim");
			SV.coins = 250;
			fd_open_shop();
			global.t_step = 100000;
		}
	}
	if (n == 100010) fd_test_shot("loja");
	if (n == 100011) fd_turn(1);
	if (n == 100040) fd_test_shot("loja2");
	if (n == 100041) fd_buy();
	if (n == 100050) {
		fd_test_shot("loja3");
		var file = file_text_open_write("teste_fotos.txt");
		file_text_write_string(file, global.t_log);
		file_text_close(file);
		game_end();
	}
}
