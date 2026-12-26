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
void car_err_fun(double *nom_x, double *delta_x, double *out_3060341778172954987);
void car_inv_err_fun(double *nom_x, double *true_x, double *out_1742691003117558433);
void car_H_mod_fun(double *state, double *out_4506972214085944795);
void car_f_fun(double *state, double dt, double *out_5535887031299545588);
void car_F_fun(double *state, double dt, double *out_5094137397406095057);
void car_h_25(double *state, double *unused, double *out_490621762434508712);
void car_H_25(double *state, double *unused, double *out_9036080034438941981);
void car_h_24(double *state, double *unused, double *out_4171699099139191453);
void car_H_24(double *state, double *unused, double *out_3762585751525929387);
void car_h_30(double *state, double *unused, double *out_3146827765819513638);
void car_H_30(double *state, double *unused, double *out_6517747075931693354);
void car_h_26(double *state, double *unused, double *out_1042977533000959642);
void car_H_26(double *state, double *unused, double *out_5669160720396553411);
void car_h_27(double *state, double *unused, double *out_267228382726310098);
void car_H_27(double *state, double *unused, double *out_8692510387732118265);
void car_h_29(double *state, double *unused, double *out_3252213751594335508);
void car_H_29(double *state, double *unused, double *out_6007515731617301170);
void car_h_28(double *state, double *unused, double *out_6369747818459504488);
void car_H_28(double *state, double *unused, double *out_7356829325022719872);
void car_h_31(double *state, double *unused, double *out_3762215796329204445);
void car_H_31(double *state, double *unused, double *out_5042952618163201935);
void car_predict(double *in_x, double *in_P, double *in_Q, double dt);
void car_set_rotational_inertia(double x);
void car_set_center_to_front(double x);
void car_set_center_to_rear(double x);
void car_set_stiffness_front(double x);
void car_set_stiffness_rear(double x);
}