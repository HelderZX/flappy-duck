if (window_get_width() != global.win_w || window_get_height() != global.win_h) fd_resize();
if (global.frame == 2 && os_type == os_windows) window_center();
if (global.test != "") fd_test_step();
else fd_input();
fd_step();
