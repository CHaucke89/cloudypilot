#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_5453172820625395345);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_6190771475424776070);
void pose_H_mod_fun(double *state, double *out_8964193614631446960);
void pose_f_fun(double *state, double dt, double *out_921221235965803892);
void pose_F_fun(double *state, double dt, double *out_1703923808686855256);
void pose_h_4(double *state, double *unused, double *out_1002946219587072965);
void pose_H_4(double *state, double *unused, double *out_3860168589964084814);
void pose_h_10(double *state, double *unused, double *out_602936159498375931);
void pose_H_10(double *state, double *unused, double *out_3074975571173191715);
void pose_h_13(double *state, double *unused, double *out_1260307614382430510);
void pose_H_13(double *state, double *unused, double *out_3750462618352616115);
void pose_h_14(double *state, double *unused, double *out_958506443577669168);
void pose_H_14(double *state, double *unused, double *out_103072266375399715);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}