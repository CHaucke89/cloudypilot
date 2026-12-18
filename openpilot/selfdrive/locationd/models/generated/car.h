#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void car_err_fun(double *nom_x, double *delta_x, double *out_3592674513528787056);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_9127704021220340430);
void car_H_mod_fun(double *state, double *out_327519162636378358);
void car_f_fun(double *state, double dt, double *out_7527961282036113749);
void car_F_fun(double *state, double dt, double *out_1487762247863840134);
void car_h_25(double *state, double *unused, double *out_1853506777293184056);
void car_H_25(double *state, double *unused, double *out_1819639774641002054);
void car_h_24(double *state, double *unused, double *out_1524470704870562476);
void car_H_24(double *state, double *unused, double *out_7408425411428193171);
void car_h_30(double *state, double *unused, double *out_1783942750960838294);
void car_H_30(double *state, double *unused, double *out_6347336104768610252);
void car_h_26(double *state, double *unused, double *out_7680832150741872557);
void car_H_26(double *state, double *unused, double *out_5561143093515058278);
void car_h_27(double *state, double *unused, double *out_9158093861987666747);
void car_H_27(double *state, double *unused, double *out_8522099416569035163);
void car_h_29(double *state, double *unused, double *out_2387258635637315811);
void car_H_29(double *state, double *unused, double *out_5837104760454218068);
void car_h_28(double *state, double *unused, double *out_6553688541178969096);
void car_H_28(double *state, double *unused, double *out_7527240296185802974);
void car_h_31(double *state, double *unused, double *out_4313607262677950247);
void car_H_31(double *state, double *unused, double *out_6187351195748409754);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}