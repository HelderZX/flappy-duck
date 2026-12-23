// Flappy Duck. Medidas do jogo: 216 × 384, 60 passos por segundo. Em ecrãs mais altos há mais
// céu e mais chão; a zona de jogo não muda.

#macro W 216
#macro H 384
#macro GAP 64
#macro EASY_GAP 14       // folga a mais no primeiro tronco, que se perde ao longo dos sete primeiros
#macro MAX_COINS 9999
#macro DUCK_X 32
#macro SKY_EVERY 15      // pontos até a hora do dia mudar
#macro CROW_FROM 10      // pontos a partir dos quais aparecem corvos
#macro SWAY_FROM 25      // pontos a partir dos quais há troncos que se mexem
#macro LANDED 30         // passos que o quadro do fim leva a cair
#macro MEDAL_AT 85       // passo da tela de fim em que aparece a medalha
#macro START_COUNT 60    // passos de cada número da contagem antes de a partida começar (3 segundos ao todo)
#macro COUNT 40          // passos de cada número da contagem ao voltar da pausa
#macro BACK 150          // passos até o voo estar outra vez à velocidade normal

#macro G global.game
#macro SV global.save
#macro SHOP global.shop
#macro TOP global.top_       // céu a mais, acima da zona de jogo
#macro SAFE global.safe      // espaço da câmara do telemóvel
#macro VIEW_H global.view_h  // altura visível, em pixels do jogo

function fd_init() {
	// Em ecrãs de toque o GameMaker conta dois toques seguidos como um clique do botão direito: o segundo
	// toque não chegava ao jogo como toque. Desligado, cada toque é um toque
	device_mouse_dbclick_enable(false);
	// Cada pato: desenho, preço, a cor das penas que solta ao bater e a linha onde começa a cabeça
	// ou o chapéu. A posição na lista é o que fica guardado no progresso, por isso os novos entram
	// sempre no fim; a loja é que os põe por preço.
	global.ducks = [
		{ sprite: "duck01", price: 0, crown: 2, feathers: [0xffffff, 0xc7cfdd] },
		{ sprite: "duck02", price: 5, crown: 2, feathers: [0x8a4836, 0x1e6f50] },
		{ sprite: "duck03", price: 80, crown: 2, feathers: [0xffc825, 0xffeb57] },
		{ sprite: "duck04", price: 125, crown: 0, feathers: [0x92a1b9, 0x657392] },
		{ sprite: "duck05", price: 400, crown: 2, feathers: [0xea323c, 0xc42430] },
		{ sprite: "duck06", price: 800, crown: 2, feathers: [0xffffff, 0x92a1b9] },
		{ sprite: "duck_mandarim", price: 40, crown: 14, feathers: [0xffa214, 0x1e6f50, 0x622461] },
		{ sprite: "duck_pirata", price: 200, crown: 8, feathers: [0x0069aa, 0xffc825, 0xc7cfdd] },
		{ sprite: "duck_ninja", price: 300, crown: 14, feathers: [0x3a4466, 0xea323c] },
		{ sprite: "duck_feiticeiro", price: 500, crown: 2, feathers: [0x93388f, 0xffeb57] },
		{ sprite: "duck_astronauta", price: 600, crown: 8, feathers: [0xffffff, 0xffa214, 0x94fdff] },
		{ sprite: "duck_barcelos", price: 1000, crown: 10, feathers: [0x272727, 0xea323c, 0xffc825, 0x0098dc] },
		{ sprite: "duck_galaxia", price: 1200, crown: 14, feathers: [0xca52c9, 0x94fdff, 0xffffff] },
		{ sprite: "duck_fenix", price: 1500, crown: 10, feathers: [0xffeb57, 0xffa214, 0xea323c] },
	];
	// A prateleira da loja: os patos por ordem de preço
	global.shelf = [];
	for (var n = 0; n < array_length(global.ducks); n++) {
		var at = 0;
		while (at < n && global.ducks[global.shelf[at]].price <= global.ducks[n].price) at++;
		array_insert(global.shelf, at, n);
	}

	// Horas do dia, com a cor que continua o desenho para cima e para baixo
	global.skies = ["wallpaper01", "sky_dusk", "sky_night", "sky_dawn"];
	global.edges = {
		wallpaper01: [0x006bac, 0x0a2638],
		wallpaper02: [0x103d48, 0x0c2e44],
		sky_dusk: [0x4a306e, 0x241e3e],
		sky_night: [0x080e26, 0x061a3e],
		sky_dawn: [0x5c74b2, 0x202c4c],
	};

	// O que se apanha, e quantos passos dura
	global.power_names = ["bubble_small", "magnet", "hourglass", "feather"];
	global.powers = {
		bubble_small: 0, // aguenta um choque
		magnet: 480,     // puxa as moedas
		hourglass: 420,  // abranda tudo menos o pato
		feather: 480,    // cada moeda vale duas
	};
	global.medals = [10, 25, 50]; // bronze, prata, ouro

	global.buttons = ["store", "sound", "exit", "previous", "next", "buy", "pause", "leave", "resume", "mute", "home", "again", "shop"];

	global.screen = "home";
	global.frame = 0;
	global.scroll = 0;
	global.transition = undefined;
	global.game = undefined;
	global.shop = undefined;
	global.logo = { y: 148, v: 0.25 };

	global.held = "";          // botão debaixo do dedo
	global.pending = undefined; // botão largado, à espera de se ver afundar
	global.down = undefined;

	global.alpha = 1;
	global.surf = -1;
	global.k = 1;
	global.css = 1;
	global.ox = 0;
	global.oy = 0;
	global.view_h = H;
	global.top_ = 0;
	global.safe = 0;
	global.sx = 0; // desvio do abanão
	global.sy = 0;
	global.browser = os_browser != browser_not_a_browser;
	global.finger = -1; // no browser, o dedo que está a carregar
	fd_test_find();
	global.lcg = global.test != "" ? 12345 : 0;
	fd_art_init();

	fd_load();
	global.snd_ready = false;
	fd_resize();
}

// Cores escritas como na web (0xRRGGBB); o GameMaker guarda-as ao contrário
function fd_rgb(c) {
	return (c mod 256) * 65536 + (floor(c / 256) mod 256) * 256 + floor(c / 65536);
}

// Arredonda como o resto do jogo sempre arredondou: as metades sobem
function fd_round(v) {
	return floor(v + 0.5);
}

function fd_digits(n) {
	return string_length(string(n));
}

// Um número ao acaso entre 0 e 1. Nos testes sai de uma sequência conhecida, para se poder
// repetir a mesma partida.
function fd_random() {
	if (global.lcg == 0) return random(1);
	global.lcg = (global.lcg * 16807) mod 2147483647;
	return global.lcg / 2147483647;
}

function fd_owned(n) {
	return n < array_length(SV.owned) && SV.owned[n];
}

// O pato que está à frente na loja
function fd_shown() {
	return global.shelf[SHOP.place];
}

// Quantos pixels do ecrã tem cada pixel da página do browser (fora do browser, 1)
function fd_ratio() {
	return global.browser ? max(1, fd_browser_ratio()) : 1;
}

// O tamanho do sítio onde o jogo se desenha: a janela, ou a página no browser, em pixels do ecrã
function fd_screen_w() {
	return global.browser ? floor(browser_width * fd_ratio()) : window_get_width();
}

function fd_screen_h() {
	return global.browser ? floor(browser_height * fd_ratio()) : window_get_height();
}
