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
void car_err_fun(double *nom_x, double *delta_x, double *out_2568469634576261036);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_4592597527989175288);
void car_H_mod_fun(double *state, double *out_2252593087849698555);
void car_f_fun(double *state, double dt, double *out_9006423149315097870);
void car_F_fun(double *state, double dt, double *out_806134515863177186);
void car_h_25(double *state, double *unused, double *out_4845106714256946703);
void car_H_25(double *state, double *unused, double *out_7000962759947615824);
void car_h_24(double *state, double *unused, double *out_1109099115789082193);
void car_H_24(double *state, double *unused, double *out_5634395682739158827);
void car_h_30(double *state, double *unused, double *out_1925728512093404233);
void car_H_30(double *state, double *unused, double *out_6871623812804375754);
void car_h_26(double *state, double *unused, double *out_235280677357723273);
void car_H_26(double *state, double *unused, double *out_3259459441073559600);
void car_h_27(double *state, double *unused, double *out_3677362913180804966);
void car_H_27(double *state, double *unused, double *out_4696860501003950843);
void car_h_29(double *state, double *unused, double *out_8613933964688086521);
void car_H_29(double *state, double *unused, double *out_7381855157118767938);
void car_h_28(double *state, double *unused, double *out_8903270129016129913);
void car_H_28(double *state, double *unused, double *out_4947128045699726061);
void car_h_31(double *state, double *unused, double *out_6438954902340631762);
void car_H_31(double *state, double *unused, double *out_7031608721824576252);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}