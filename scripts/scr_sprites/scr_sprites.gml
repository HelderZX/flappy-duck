// Feito por tools/gamemaker.py a partir dos desenhos: não editar à mão.

#macro VERSION 6

function fd_art_init() {
	global.art = {};
	fd_art_add("bubble", spr_bubble);
	fd_art_add("bubble_small", spr_bubble_small);
	fd_art_add("button_again", spr_button_again);
	fd_art_add("button_choose", spr_button_choose);
	fd_art_add("button_exit", spr_button_exit);
	fd_art_add("button_home", spr_button_home);
	fd_art_add("button_pause", spr_button_pause);
	fd_art_add("button_resume", spr_button_resume);
	fd_art_add("button_sound", spr_button_sound);
	fd_art_add("button_sound_small", spr_button_sound_small);
	fd_art_add("button_store", spr_button_store);
	fd_art_add("button_store_small", spr_button_store_small);
	fd_art_add("check", spr_check);
	fd_art_add("coin", spr_coin);
	fd_art_add("count", spr_count);
	fd_art_add("crow", spr_crow);
	fd_art_add("crow_night", spr_crow_night);
	fd_art_add("duck01", spr_duck01);
	fd_art_add("duck02", spr_duck02);
	fd_art_add("duck03", spr_duck03);
	fd_art_add("duck04", spr_duck04);
	fd_art_add("duck05", spr_duck05);
	fd_art_add("duck06", spr_duck06);
	fd_art_add("duck_astronauta", spr_duck_astronauta);
	fd_art_add("duck_barcelos", spr_duck_barcelos);
	fd_art_add("duck_feiticeiro", spr_duck_feiticeiro);
	fd_art_add("duck_fenix", spr_duck_fenix);
	fd_art_add("duck_galaxia", spr_duck_galaxia);
	fd_art_add("duck_mandarim", spr_duck_mandarim);
	fd_art_add("duck_ninja", spr_duck_ninja);
	fd_art_add("duck_pirata", spr_duck_pirata);
	fd_art_add("end_title", spr_end_title);
	fd_art_add("feather", spr_feather);
	fd_art_add("frame", spr_frame);
	fd_art_add("fundo_ceu", spr_fundo_ceu);
	fd_art_add("fundo_chao", spr_fundo_chao);
	fd_art_add("fundo_longe", spr_fundo_longe);
	fd_art_add("fundo_mata", spr_fundo_mata);
	fd_art_add("fundo_meia", spr_fundo_meia);
	fd_art_add("fundo_meio", spr_fundo_meio);
	fd_art_add("fundo_nuvens", spr_fundo_nuvens);
	fd_art_add("fundo_perto", spr_fundo_perto);
	fd_art_add("fundo_serra", spr_fundo_serra);
	fd_art_add("goal_all", spr_goal_all);
	fd_art_add("goal_buy", spr_goal_buy);
	fd_art_add("goal_coin", spr_goal_coin);
	fd_art_add("goal_coins", spr_goal_coins);
	fd_art_add("goal_missing", spr_goal_missing);
	fd_art_add("goal_missing_one", spr_goal_missing_one);
	fd_art_add("goal_point", spr_goal_point);
	fd_art_add("goal_points", spr_goal_points);
	fd_art_add("hourglass", spr_hourglass);
	fd_art_add("label_coins", spr_label_coins);
	fd_art_add("label_points", spr_label_points);
	fd_art_add("label_record", spr_label_record);
	fd_art_add("label_version", spr_label_version);
	fd_art_add("lake", spr_lake);
	fd_art_add("lily", spr_lily);
	fd_art_add("logo", spr_logo);
	fd_art_add("magnet", spr_magnet);
	fd_art_add("medal", spr_medal);
	fd_art_add("medal_empty", spr_medal_empty);
	fd_art_add("name_bubble_small", spr_name_bubble_small);
	fd_art_add("name_feather", spr_name_feather);
	fd_art_add("name_hourglass", spr_name_hourglass);
	fd_art_add("name_magnet", spr_name_magnet);
	fd_art_add("nest", spr_nest);
	fd_art_add("new_record", spr_new_record);
	fd_art_add("numbers", spr_numbers);
	fd_art_add("numbers2", spr_numbers2);
	fd_art_add("pause_title", spr_pause_title);
	fd_art_add("pixel", spr_pixel);
	fd_art_add("plus", spr_plus);
	fd_art_add("reeds", spr_reeds);
	fd_art_add("star", spr_star);
	fd_art_add("swim_duck01", spr_swim_duck01);
	fd_art_add("swim_duck02", spr_swim_duck02);
	fd_art_add("swim_duck03", spr_swim_duck03);
	fd_art_add("swim_duck04", spr_swim_duck04);
	fd_art_add("swim_duck05", spr_swim_duck05);
	fd_art_add("swim_duck06", spr_swim_duck06);
	fd_art_add("swim_duck_astronauta", spr_swim_duck_astronauta);
	fd_art_add("swim_duck_barcelos", spr_swim_duck_barcelos);
	fd_art_add("swim_duck_feiticeiro", spr_swim_duck_feiticeiro);
	fd_art_add("swim_duck_fenix", spr_swim_duck_fenix);
	fd_art_add("swim_duck_galaxia", spr_swim_duck_galaxia);
	fd_art_add("swim_duck_mandarim", spr_swim_duck_mandarim);
	fd_art_add("swim_duck_ninja", spr_swim_duck_ninja);
	fd_art_add("swim_duck_pirata", spr_swim_duck_pirata);
	fd_art_add("swim_duckling", spr_swim_duckling);
	fd_art_add("transition", spr_transition);
	fd_art_add("trunk_down", spr_trunk_down);
	fd_art_add("trunk_up", spr_trunk_up);
}

function fd_layers() {
	return [
		{ name: "fundo_ceu", y: -66, speed: 0, drift: 0 },
		{ name: "fundo_nuvens", y: 146, speed: 0.06, drift: 0.03 },
		{ name: "fundo_longe", y: 164, speed: 0.14, drift: 0 },
		{ name: "fundo_meia", y: 168, speed: 0.26, drift: 0 },
		{ name: "fundo_serra", y: 142, speed: 0.45, drift: 0 },
		{ name: "fundo_mata", y: 228, speed: 0.65, drift: 0 },
		{ name: "fundo_meio", y: 226, speed: 0.85, drift: 0 },
		{ name: "fundo_perto", y: 232, speed: 1.1, drift: 0 },
		{ name: "fundo_chao", y: 318, speed: 1.4, drift: 0 },
	];
}

function fd_art_add(name, spr) {
	global.art[$ name] = { spr: spr, w: sprite_get_width(spr), h: sprite_get_height(spr), n: sprite_get_number(spr),
		ox: sprite_get_xoffset(spr), oy: sprite_get_yoffset(spr) };
}

function fd_art(name) {
	return global.art[$ name];
}
