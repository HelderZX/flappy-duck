fd_init();
global.shown = false; // no browser, a página de espera sai quando o jogo dá o primeiro passo
if (global.test != "") fd_test_start();
else if (os_type == os_windows && !global.browser) window_set_size(432, 768);
