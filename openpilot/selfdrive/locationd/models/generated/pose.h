#pragma once
#include "rednose/helpers/ekf.h"
extern "C" {
void pose_update_4(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_10(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_13(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_update_14(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea);
void pose_err_fun(double *nom_x, double *delta_x, double *out_7235330630460838500);
void pose_inv_err_fun(double *nom_x, double *true_x, double *out_1117441300184766301);
void pose_H_mod_fun(double *state, double *out_2433170971593733692);
void pose_f_fun(double *state, double dt, double *out_3643169537466585517);
void pose_F_fun(double *state, double dt, double *out_8311163267308571660);
void pose_h_4(double *state, double *unused, double *out_219487443698006818);
void pose_H_4(double *state, double *unused, double *out_1679009969539021085);
void pose_h_10(double *state, double *unused, double *out_4816159221483496394);
void pose_H_10(double *state, double *unused, double *out_8986561101865909367);
void pose_h_13(double *state, double *unused, double *out_1351464895098337424);
void pose_H_13(double *state, double *unused, double *out_5931621238777679844);
void pose_h_14(double *state, double *unused, double *out_5955225641132209249);
void pose_H_14(double *state, double *unused, double *out_2284230886800463444);
void pose_predict(double *in_x, double *in_P, double *in_Q, double dt);
}