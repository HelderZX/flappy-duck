// O que o GameMaker não sabe perguntar ao browser.

// Toques e cliques no jogo, guardados pela ordem em que acontecem. Cada um:
// [0 pousou | 1 mexeu | 2 levantou, dedo, x, y, botão], com x e y em pixels da página
var fd_events = [];
var fd_event = null;
var fd_left = 0;

(function () {
	var fingers = [];
	function finger(id, add) {
		var at = fingers.indexOf(id);
		if (at < 0 && add) {
			at = fingers.indexOf(-1);
			if (at < 0) at = fingers.length;
			fingers[at] = id;
		}
		return at;
	}
	function note(kind, e) {
		if (kind === 0 && e.target !== document.getElementById("canvas")) return;
		var d = finger(e.pointerId, kind === 0);
		if (d < 0) return;
		if (kind === 2) fingers[d] = -1;
		fd_events.push([kind, d, e.clientX, e.clientY, e.button]);
	}
	window.addEventListener("pointerdown", function (e) { note(0, e); }, true);
	window.addEventListener("pointermove", function (e) { note(1, e); }, true);
	window.addEventListener("pointerup", function (e) { note(2, e); }, true);
	window.addEventListener("pointercancel", function (e) { note(2, e); }, true);
	// Ao sair da página nenhum dedo fica preso, e o jogo fica a saber que se saiu
	document.addEventListener("visibilitychange", function () { if (document.hidden) fd_left = 1; });
	window.addEventListener("blur", function () {
		fd_left = 1;
		for (var d = 0; d < fingers.length; d++) {
			if (fingers[d] !== -1) fd_events.push([2, d, -1, -1, 0]);
			fingers[d] = -1;
		}
	});
})();

// Passa ao toque seguinte; 0 quando já não há mais
function fd_browser_next() {
	fd_event = fd_events.length ? fd_events.shift() : null;
	return fd_event ? 1 : 0;
}

// Um dado do toque atual: 0 o que foi, 1 o dedo, 2 x, 3 y, 4 o botão do rato
function fd_browser_event(what) {
	return fd_event ? fd_event[what] : -1;
}

// 1 se a página deixou de estar à vista desde a última vez que se perguntou
function fd_browser_left() {
	var was = fd_left;
	fd_left = 0;
	return was;
}

// Quantos pixels do ecrã cabem num pixel da página: 1 num monitor comum, 2 a 3 num telemóvel
function fd_browser_ratio() {
	return window.devicePixelRatio || 1;
}

// 1 se o aparelho se usa com o dedo
function fd_browser_touch() {
	return window.matchMedia && window.matchMedia("(pointer: coarse)").matches ? 1 : 0;
}

// O jogo já corre: tira a página de espera que o cobria
function fd_browser_started() {
	var wait = document.getElementById("espera");
	if (wait) wait.parentNode.removeChild(wait);
	return 1;
}
