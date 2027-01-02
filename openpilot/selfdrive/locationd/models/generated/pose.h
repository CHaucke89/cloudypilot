#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_7579935208380004027);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_8631908315377645211);
void pose_H_mod_fun(double *state, double *out_285309978218370962);
void pose_f_fun(double *state, double dt, double *out_1867157520530755304);
void pose_F_fun(double *state, double dt, double *out_6892552213515728852);
void pose_h_4(double *state, double *unused, double *out_2129150644917368432);
void pose_H_4(double *state, double *unused, double *out_5562771828533587759);
void pose_h_10(double *state, double *unused, double *out_6019065604888753173);
void pose_H_10(double *state, double *unused, double *out_4301787441557957743);
void pose_h_13(double *state, double *unused, double *out_8259204310798265769);
void pose_H_13(double *state, double *unused, double *out_2350498003201254958);
void pose_h_14(double *state, double *unused, double *out_6645559502072361184);
void pose_H_14(double *state, double *unused, double *out_1599530972194103230);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}