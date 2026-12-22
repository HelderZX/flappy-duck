fd_init();
if (global.test != "") fd_test_start();
else if (os_type == os_windows && !global.browser) window_set_size(432, 768);
