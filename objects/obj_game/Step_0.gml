if (fd_screen_w() != global.win_w || fd_screen_h() != global.win_h) fd_resize();
if (global.browser && !global.shown) { global.shown = true; fd_browser_started(); }
if (global.frame == 2 && os_type == os_windows && !global.browser) window_center();
if (!global.snd_ready && audio_system_is_initialised()) { fd_sounds_init(); global.snd_ready = true; }
if (global.test != "") fd_test_step();
else fd_input();
fd_step();
fd_music();
