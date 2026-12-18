#include "car.h"

namespace {
#define DIM 9
#define EDIM 9
#define MEDIM 9
typedef void (*Hfun)(double *, double *, double *);

double rotational_inertia;

void set_rotational_inertia(double x){ rotational_inertia = x;}

double center_to_front;

void set_center_to_front(double x){ center_to_front = x;}

double center_to_rear;

void set_center_to_rear(double x){ center_to_rear = x;}

double stiffness_front;

void set_stiffness_front(double x){ stiffness_front = x;}

double stiffness_rear;

void set_stiffness_rear(double x){ stiffness_rear = x;}
const static double MAHA_THRESH_25 = 3.8414588206941227;
const static double MAHA_THRESH_24 = 5.991464547107981;
const static double MAHA_THRESH_30 = 3.8414588206941227;
const static double MAHA_THRESH_26 = 3.8414588206941227;
const static double MAHA_THRESH_27 = 3.8414588206941227;
const static double MAHA_THRESH_29 = 3.8414588206941227;
const static double MAHA_THRESH_28 = 3.8414588206941227;
const static double MAHA_THRESH_31 = 3.8414588206941227;

/******************************************************************************
 *                      Code generated with SymPy 1.14.0                      *
 *                                                                            *
 *              See http://www.sympy.org/ for more information.               *
 *                                                                            *
 *                         This file is part of 'ekf'                         *
 ******************************************************************************/
void err_fun(double *nom_x, double *delta_x, double *out_3592674513528787056) {
   out_3592674513528787056[0] = delta_x[0] + nom_x[0];
   out_3592674513528787056[1] = delta_x[1] + nom_x[1];
   out_3592674513528787056[2] = delta_x[2] + nom_x[2];
   out_3592674513528787056[3] = delta_x[3] + nom_x[3];
   out_3592674513528787056[4] = delta_x[4] + nom_x[4];
   out_3592674513528787056[5] = delta_x[5] + nom_x[5];
   out_3592674513528787056[6] = delta_x[6] + nom_x[6];
   out_3592674513528787056[7] = delta_x[7] + nom_x[7];
   out_3592674513528787056[8] = delta_x[8] + nom_x[8];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_9127704021220340430) {
   out_9127704021220340430[0] = -nom_x[0] + true_x[0];
   out_9127704021220340430[1] = -nom_x[1] + true_x[1];
   out_9127704021220340430[2] = -nom_x[2] + true_x[2];
   out_9127704021220340430[3] = -nom_x[3] + true_x[3];
   out_9127704021220340430[4] = -nom_x[4] + true_x[4];
   out_9127704021220340430[5] = -nom_x[5] + true_x[5];
   out_9127704021220340430[6] = -nom_x[6] + true_x[6];
   out_9127704021220340430[7] = -nom_x[7] + true_x[7];
   out_9127704021220340430[8] = -nom_x[8] + true_x[8];
}
void H_mod_fun(double *state, double *out_327519162636378358) {
   out_327519162636378358[0] = 1.0;
   out_327519162636378358[1] = 0.0;
   out_327519162636378358[2] = 0.0;
   out_327519162636378358[3] = 0.0;
   out_327519162636378358[4] = 0.0;
   out_327519162636378358[5] = 0.0;
   out_327519162636378358[6] = 0.0;
   out_327519162636378358[7] = 0.0;
   out_327519162636378358[8] = 0.0;
   out_327519162636378358[9] = 0.0;
   out_327519162636378358[10] = 1.0;
   out_327519162636378358[11] = 0.0;
   out_327519162636378358[12] = 0.0;
   out_327519162636378358[13] = 0.0;
   out_327519162636378358[14] = 0.0;
   out_327519162636378358[15] = 0.0;
   out_327519162636378358[16] = 0.0;
   out_327519162636378358[17] = 0.0;
   out_327519162636378358[18] = 0.0;
   out_327519162636378358[19] = 0.0;
   out_327519162636378358[20] = 1.0;
   out_327519162636378358[21] = 0.0;
   out_327519162636378358[22] = 0.0;
   out_327519162636378358[23] = 0.0;
   out_327519162636378358[24] = 0.0;
   out_327519162636378358[25] = 0.0;
   out_327519162636378358[26] = 0.0;
   out_327519162636378358[27] = 0.0;
   out_327519162636378358[28] = 0.0;
   out_327519162636378358[29] = 0.0;
   out_327519162636378358[30] = 1.0;
   out_327519162636378358[31] = 0.0;
   out_327519162636378358[32] = 0.0;
   out_327519162636378358[33] = 0.0;
   out_327519162636378358[34] = 0.0;
   out_327519162636378358[35] = 0.0;
   out_327519162636378358[36] = 0.0;
   out_327519162636378358[37] = 0.0;
   out_327519162636378358[38] = 0.0;
   out_327519162636378358[39] = 0.0;
   out_327519162636378358[40] = 1.0;
   out_327519162636378358[41] = 0.0;
   out_327519162636378358[42] = 0.0;
   out_327519162636378358[43] = 0.0;
   out_327519162636378358[44] = 0.0;
   out_327519162636378358[45] = 0.0;
   out_327519162636378358[46] = 0.0;
   out_327519162636378358[47] = 0.0;
   out_327519162636378358[48] = 0.0;
   out_327519162636378358[49] = 0.0;
   out_327519162636378358[50] = 1.0;
   out_327519162636378358[51] = 0.0;
   out_327519162636378358[52] = 0.0;
   out_327519162636378358[53] = 0.0;
   out_327519162636378358[54] = 0.0;
   out_327519162636378358[55] = 0.0;
   out_327519162636378358[56] = 0.0;
   out_327519162636378358[57] = 0.0;
   out_327519162636378358[58] = 0.0;
   out_327519162636378358[59] = 0.0;
   out_327519162636378358[60] = 1.0;
   out_327519162636378358[61] = 0.0;
   out_327519162636378358[62] = 0.0;
   out_327519162636378358[63] = 0.0;
   out_327519162636378358[64] = 0.0;
   out_327519162636378358[65] = 0.0;
   out_327519162636378358[66] = 0.0;
   out_327519162636378358[67] = 0.0;
   out_327519162636378358[68] = 0.0;
   out_327519162636378358[69] = 0.0;
   out_327519162636378358[70] = 1.0;
   out_327519162636378358[71] = 0.0;
   out_327519162636378358[72] = 0.0;
   out_327519162636378358[73] = 0.0;
   out_327519162636378358[74] = 0.0;
   out_327519162636378358[75] = 0.0;
   out_327519162636378358[76] = 0.0;
   out_327519162636378358[77] = 0.0;
   out_327519162636378358[78] = 0.0;
   out_327519162636378358[79] = 0.0;
   out_327519162636378358[80] = 1.0;
}
void f_fun(double *state, double dt, double *out_7527961282036113749) {
   out_7527961282036113749[0] = state[0];
   out_7527961282036113749[1] = state[1];
   out_7527961282036113749[2] = state[2];
   out_7527961282036113749[3] = state[3];
   out_7527961282036113749[4] = state[4];
   out_7527961282036113749[5] = dt*(stiffness_front*(-state[2] - state[3] + state[7])*state[0]/state[1] + (-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/state[4] + ((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4])*state[6] - 9.8100000000000005*state[8]) + state[5];
   out_7527961282036113749[6] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*state[4])) + state[6];
   out_7527961282036113749[7] = state[7];
   out_7527961282036113749[8] = state[8];
}
void F_fun(double *state, double dt, double *out_1487762247863840134) {
   out_1487762247863840134[0] = 1;
   out_1487762247863840134[1] = 0;
   out_1487762247863840134[2] = 0;
   out_1487762247863840134[3] = 0;
   out_1487762247863840134[4] = 0;
   out_1487762247863840134[5] = 0;
   out_1487762247863840134[6] = 0;
   out_1487762247863840134[7] = 0;
   out_1487762247863840134[8] = 0;
   out_1487762247863840134[9] = 0;
   out_1487762247863840134[10] = 1;
   out_1487762247863840134[11] = 0;
   out_1487762247863840134[12] = 0;
   out_1487762247863840134[13] = 0;
   out_1487762247863840134[14] = 0;
   out_1487762247863840134[15] = 0;
   out_1487762247863840134[16] = 0;
   out_1487762247863840134[17] = 0;
   out_1487762247863840134[18] = 0;
   out_1487762247863840134[19] = 0;
   out_1487762247863840134[20] = 1;
   out_1487762247863840134[21] = 0;
   out_1487762247863840134[22] = 0;
   out_1487762247863840134[23] = 0;
   out_1487762247863840134[24] = 0;
   out_1487762247863840134[25] = 0;
   out_1487762247863840134[26] = 0;
   out_1487762247863840134[27] = 0;
   out_1487762247863840134[28] = 0;
   out_1487762247863840134[29] = 0;
   out_1487762247863840134[30] = 1;
   out_1487762247863840134[31] = 0;
   out_1487762247863840134[32] = 0;
   out_1487762247863840134[33] = 0;
   out_1487762247863840134[34] = 0;
   out_1487762247863840134[35] = 0;
   out_1487762247863840134[36] = 0;
   out_1487762247863840134[37] = 0;
   out_1487762247863840134[38] = 0;
   out_1487762247863840134[39] = 0;
   out_1487762247863840134[40] = 1;
   out_1487762247863840134[41] = 0;
   out_1487762247863840134[42] = 0;
   out_1487762247863840134[43] = 0;
   out_1487762247863840134[44] = 0;
   out_1487762247863840134[45] = dt*(stiffness_front*(-state[2] - state[3] + state[7])/state[1] + (-stiffness_front - stiffness_rear)*state[5]/state[4] + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[6]/state[4]);
   out_1487762247863840134[46] = -dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/pow(state[1], 2);
   out_1487762247863840134[47] = -dt*stiffness_front*state[0]/state[1];
   out_1487762247863840134[48] = -dt*stiffness_front*state[0]/state[1];
   out_1487762247863840134[49] = dt*(-(-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/pow(state[4], 2) + (-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/pow(state[4], 2) - 1)*state[6]);
   out_1487762247863840134[50] = dt*(-stiffness_front*state[0] - stiffness_rear*state[0])/state[4] + 1;
   out_1487762247863840134[51] = dt*((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4]);
   out_1487762247863840134[52] = dt*stiffness_front*state[0]/state[1];
   out_1487762247863840134[53] = -9.8100000000000005*dt;
   out_1487762247863840134[54] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front - pow(center_to_rear, 2)*stiffness_rear)*state[6]/(rotational_inertia*state[4]));
   out_1487762247863840134[55] = -center_to_front*dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*pow(state[1], 2));
   out_1487762247863840134[56] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_1487762247863840134[57] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_1487762247863840134[58] = dt*(-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*pow(state[4], 2)) - (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*pow(state[4], 2)));
   out_1487762247863840134[59] = dt*(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/(rotational_inertia*state[4]);
   out_1487762247863840134[60] = dt*(-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])/(rotational_inertia*state[4]) + 1;
   out_1487762247863840134[61] = center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_1487762247863840134[62] = 0;
   out_1487762247863840134[63] = 0;
   out_1487762247863840134[64] = 0;
   out_1487762247863840134[65] = 0;
   out_1487762247863840134[66] = 0;
   out_1487762247863840134[67] = 0;
   out_1487762247863840134[68] = 0;
   out_1487762247863840134[69] = 0;
   out_1487762247863840134[70] = 1;
   out_1487762247863840134[71] = 0;
   out_1487762247863840134[72] = 0;
   out_1487762247863840134[73] = 0;
   out_1487762247863840134[74] = 0;
   out_1487762247863840134[75] = 0;
   out_1487762247863840134[76] = 0;
   out_1487762247863840134[77] = 0;
   out_1487762247863840134[78] = 0;
   out_1487762247863840134[79] = 0;
   out_1487762247863840134[80] = 1;
}
void h_25(double *state, double *unused, double *out_1853506777293184056) {
   out_1853506777293184056[0] = state[6];
}
void H_25(double *state, double *unused, double *out_1819639774641002054) {
   out_1819639774641002054[0] = 0;
   out_1819639774641002054[1] = 0;
   out_1819639774641002054[2] = 0;
   out_1819639774641002054[3] = 0;
   out_1819639774641002054[4] = 0;
   out_1819639774641002054[5] = 0;
   out_1819639774641002054[6] = 1;
   out_1819639774641002054[7] = 0;
   out_1819639774641002054[8] = 0;
}
void h_24(double *state, double *unused, double *out_1524470704870562476) {
   out_1524470704870562476[0] = state[4];
   out_1524470704870562476[1] = state[5];
}
void H_24(double *state, double *unused, double *out_7408425411428193171) {
   out_7408425411428193171[0] = 0;
   out_7408425411428193171[1] = 0;
   out_7408425411428193171[2] = 0;
   out_7408425411428193171[3] = 0;
   out_7408425411428193171[4] = 1;
   out_7408425411428193171[5] = 0;
   out_7408425411428193171[6] = 0;
   out_7408425411428193171[7] = 0;
   out_7408425411428193171[8] = 0;
   out_7408425411428193171[9] = 0;
   out_7408425411428193171[10] = 0;
   out_7408425411428193171[11] = 0;
   out_7408425411428193171[12] = 0;
   out_7408425411428193171[13] = 0;
   out_7408425411428193171[14] = 1;
   out_7408425411428193171[15] = 0;
   out_7408425411428193171[16] = 0;
   out_7408425411428193171[17] = 0;
}
void h_30(double *state, double *unused, double *out_1783942750960838294) {
   out_1783942750960838294[0] = state[4];
}
void H_30(double *state, double *unused, double *out_6347336104768610252) {
   out_6347336104768610252[0] = 0;
   out_6347336104768610252[1] = 0;
   out_6347336104768610252[2] = 0;
   out_6347336104768610252[3] = 0;
   out_6347336104768610252[4] = 1;
   out_6347336104768610252[5] = 0;
   out_6347336104768610252[6] = 0;
   out_6347336104768610252[7] = 0;
   out_6347336104768610252[8] = 0;
}
void h_26(double *state, double *unused, double *out_7680832150741872557) {
   out_7680832150741872557[0] = state[7];
}
void H_26(double *state, double *unused, double *out_5561143093515058278) {
   out_5561143093515058278[0] = 0;
   out_5561143093515058278[1] = 0;
   out_5561143093515058278[2] = 0;
   out_5561143093515058278[3] = 0;
   out_5561143093515058278[4] = 0;
   out_5561143093515058278[5] = 0;
   out_5561143093515058278[6] = 0;
   out_5561143093515058278[7] = 1;
   out_5561143093515058278[8] = 0;
}
void h_27(double *state, double *unused, double *out_9158093861987666747) {
   out_9158093861987666747[0] = state[3];
}
void H_27(double *state, double *unused, double *out_8522099416569035163) {
   out_8522099416569035163[0] = 0;
   out_8522099416569035163[1] = 0;
   out_8522099416569035163[2] = 0;
   out_8522099416569035163[3] = 1;
   out_8522099416569035163[4] = 0;
   out_8522099416569035163[5] = 0;
   out_8522099416569035163[6] = 0;
   out_8522099416569035163[7] = 0;
   out_8522099416569035163[8] = 0;
}
void h_29(double *state, double *unused, double *out_2387258635637315811) {
   out_2387258635637315811[0] = state[1];
}
void H_29(double *state, double *unused, double *out_5837104760454218068) {
   out_5837104760454218068[0] = 0;
   out_5837104760454218068[1] = 1;
   out_5837104760454218068[2] = 0;
   out_5837104760454218068[3] = 0;
   out_5837104760454218068[4] = 0;
   out_5837104760454218068[5] = 0;
   out_5837104760454218068[6] = 0;
   out_5837104760454218068[7] = 0;
   out_5837104760454218068[8] = 0;
}
void h_28(double *state, double *unused, double *out_6553688541178969096) {
   out_6553688541178969096[0] = state[0];
}
void H_28(double *state, double *unused, double *out_7527240296185802974) {
   out_7527240296185802974[0] = 1;
   out_7527240296185802974[1] = 0;
   out_7527240296185802974[2] = 0;
   out_7527240296185802974[3] = 0;
   out_7527240296185802974[4] = 0;
   out_7527240296185802974[5] = 0;
   out_7527240296185802974[6] = 0;
   out_7527240296185802974[7] = 0;
   out_7527240296185802974[8] = 0;
}
void h_31(double *state, double *unused, double *out_4313607262677950247) {
   out_4313607262677950247[0] = state[8];
}
void H_31(double *state, double *unused, double *out_6187351195748409754) {
   out_6187351195748409754[0] = 0;
   out_6187351195748409754[1] = 0;
   out_6187351195748409754[2] = 0;
   out_6187351195748409754[3] = 0;
   out_6187351195748409754[4] = 0;
   out_6187351195748409754[5] = 0;
   out_6187351195748409754[6] = 0;
   out_6187351195748409754[7] = 0;
   out_6187351195748409754[8] = 1;
}
#include <eigen3/Eigen/Dense>
#include <iostream>

typedef Eigen::Matrix<double, DIM, DIM, Eigen::RowMajor> DDM;
typedef Eigen::Matrix<double, EDIM, EDIM, Eigen::RowMajor> EEM;
typedef Eigen::Matrix<double, DIM, EDIM, Eigen::RowMajor> DEM;

void predict(double *in_x, double *in_P, double *in_Q, double dt) {
  typedef Eigen::Matrix<double, MEDIM, MEDIM, Eigen::RowMajor> RRM;

  double nx[DIM] = {0};
  double in_F[EDIM*EDIM] = {0};

  // functions from sympy
  f_fun(in_x, dt, nx);
  F_fun(in_x, dt, in_F);


  EEM F(in_F);
  EEM P(in_P);
  EEM Q(in_Q);

  RRM F_main = F.topLeftCorner(MEDIM, MEDIM);
  P.topLeftCorner(MEDIM, MEDIM) = (F_main * P.topLeftCorner(MEDIM, MEDIM)) * F_main.transpose();
  P.topRightCorner(MEDIM, EDIM - MEDIM) = F_main * P.topRightCorner(MEDIM, EDIM - MEDIM);
  P.bottomLeftCorner(EDIM - MEDIM, MEDIM) = P.bottomLeftCorner(EDIM - MEDIM, MEDIM) * F_main.transpose();

  P = P + dt*Q;

  // copy out state
  memcpy(in_x, nx, DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
}

// note: extra_args dim only correct when null space projecting
// otherwise 1
template <int ZDIM, int EADIM, bool MAHA_TEST>
void update(double *in_x, double *in_P, Hfun h_fun, Hfun H_fun, Hfun Hea_fun, double *in_z, double *in_R, double *in_ea, double MAHA_THRESHOLD) {
  typedef Eigen::Matrix<double, ZDIM, ZDIM, Eigen::RowMajor> ZZM;
  typedef Eigen::Matrix<double, ZDIM, DIM, Eigen::RowMajor> ZDM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, EDIM, Eigen::RowMajor> XEM;
  //typedef Eigen::Matrix<double, EDIM, ZDIM, Eigen::RowMajor> EZM;
  typedef Eigen::Matrix<double, Eigen::Dynamic, 1> X1M;
  typedef Eigen::Matrix<double, Eigen::Dynamic, Eigen::Dynamic, Eigen::RowMajor> XXM;

  double in_hx[ZDIM] = {0};
  double in_H[ZDIM * DIM] = {0};
  double in_H_mod[EDIM * DIM] = {0};
  double delta_x[EDIM] = {0};
  double x_new[DIM] = {0};


  // state x, P
  Eigen::Matrix<double, ZDIM, 1> z(in_z);
  EEM P(in_P);
  ZZM pre_R(in_R);

  // functions from sympy
  h_fun(in_x, in_ea, in_hx);
  H_fun(in_x, in_ea, in_H);
  ZDM pre_H(in_H);

  // get y (y = z - hx)
  Eigen::Matrix<double, ZDIM, 1> pre_y(in_hx); pre_y = z - pre_y;
  X1M y; XXM H; XXM R;
  if (Hea_fun){
    typedef Eigen::Matrix<double, ZDIM, EADIM, Eigen::RowMajor> ZAM;
    double in_Hea[ZDIM * EADIM] = {0};
    Hea_fun(in_x, in_ea, in_Hea);
    ZAM Hea(in_Hea);
    XXM A = Hea.transpose().fullPivLu().kernel();


    y = A.transpose() * pre_y;
    H = A.transpose() * pre_H;
    R = A.transpose() * pre_R * A;
  } else {
    y = pre_y;
    H = pre_H;
    R = pre_R;
  }
  // get modified H
  H_mod_fun(in_x, in_H_mod);
  DEM H_mod(in_H_mod);
  XEM H_err = H * H_mod;

  // Do mahalobis distance test
  if (MAHA_TEST){
    XXM a = (H_err * P * H_err.transpose() + R).inverse();
    double maha_dist = y.transpose() * a * y;
    if (maha_dist > MAHA_THRESHOLD){
      R = 1.0e16 * R;
    }
  }

  // Outlier resilient weighting
  double weight = 1;//(1.5)/(1 + y.squaredNorm()/R.sum());

  // kalman gains and I_KH
  XXM S = ((H_err * P) * H_err.transpose()) + R/weight;
  XEM KT = S.fullPivLu().solve(H_err * P.transpose());
  //EZM K = KT.transpose(); TODO: WHY DOES THIS NOT COMPILE?
  //EZM K = S.fullPivLu().solve(H_err * P.transpose()).transpose();
  //std::cout << "Here is the matrix rot:\n" << K << std::endl;
  EEM I_KH = Eigen::Matrix<double, EDIM, EDIM>::Identity() - (KT.transpose() * H_err);

  // update state by injecting dx
  Eigen::Matrix<double, EDIM, 1> dx(delta_x);
  dx  = (KT.transpose() * y);
  memcpy(delta_x, dx.data(), EDIM * sizeof(double));
  err_fun(in_x, delta_x, x_new);
  Eigen::Matrix<double, DIM, 1> x(x_new);

  // update cov
  P = ((I_KH * P) * I_KH.transpose()) + ((KT.transpose() * R) * KT);

  // copy out state
  memcpy(in_x, x.data(), DIM * sizeof(double));
  memcpy(in_P, P.data(), EDIM * EDIM * sizeof(double));
  memcpy(in_z, y.data(), y.rows() * sizeof(double));
}




}
extern "C" {

void car_update_25(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_25, H_25, NULL, in_z, in_R, in_ea, MAHA_THRESH_25);
}
void car_update_24(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<2, 3, 0>(in_x, in_P, h_24, H_24, NULL, in_z, in_R, in_ea, MAHA_THRESH_24);
}
void car_update_30(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_30, H_30, NULL, in_z, in_R, in_ea, MAHA_THRESH_30);
}
void car_update_26(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_26, H_26, NULL, in_z, in_R, in_ea, MAHA_THRESH_26);
}
void car_update_27(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_27, H_27, NULL, in_z, in_R, in_ea, MAHA_THRESH_27);
}
void car_update_29(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_29, H_29, NULL, in_z, in_R, in_ea, MAHA_THRESH_29);
}
void car_update_28(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_28, H_28, NULL, in_z, in_R, in_ea, MAHA_THRESH_28);
}
void car_update_31(double *in_x, double *in_P, double *in_z, double *in_R, double *in_ea) {
  update<1, 3, 0>(in_x, in_P, h_31, H_31, NULL, in_z, in_R, in_ea, MAHA_THRESH_31);
}
void car_err_fun(double *nom_x, double *delta_x, double *out_3592674513528787056) {
  err_fun(nom_x, delta_x, out_3592674513528787056);
}
void car_inv_err_fun(double *nom_x, double *true_x, double *out_9127704021220340430) {
  inv_err_fun(nom_x, true_x, out_9127704021220340430);
}
void car_H_mod_fun(double *state, double *out_327519162636378358) {
  H_mod_fun(state, out_327519162636378358);
}
void car_f_fun(double *state, double dt, double *out_7527961282036113749) {
  f_fun(state,  dt, out_7527961282036113749);
}
void car_F_fun(double *state, double dt, double *out_1487762247863840134) {
  F_fun(state,  dt, out_1487762247863840134);
}
void car_h_25(double *state, double *unused, double *out_1853506777293184056) {
  h_25(state, unused, out_1853506777293184056);
}
void car_H_25(double *state, double *unused, double *out_1819639774641002054) {
  H_25(state, unused, out_1819639774641002054);
}
void car_h_24(double *state, double *unused, double *out_1524470704870562476) {
  h_24(state, unused, out_1524470704870562476);
}
void car_H_24(double *state, double *unused, double *out_7408425411428193171) {
  H_24(state, unused, out_7408425411428193171);
}
void car_h_30(double *state, double *unused, double *out_1783942750960838294) {
  h_30(state, unused, out_1783942750960838294);
}
void car_H_30(double *state, double *unused, double *out_6347336104768610252) {
  H_30(state, unused, out_6347336104768610252);
}
void car_h_26(double *state, double *unused, double *out_7680832150741872557) {
  h_26(state, unused, out_7680832150741872557);
}
void car_H_26(double *state, double *unused, double *out_5561143093515058278) {
  H_26(state, unused, out_5561143093515058278);
}
void car_h_27(double *state, double *unused, double *out_9158093861987666747) {
  h_27(state, unused, out_9158093861987666747);
}
void car_H_27(double *state, double *unused, double *out_8522099416569035163) {
  H_27(state, unused, out_8522099416569035163);
}
void car_h_29(double *state, double *unused, double *out_2387258635637315811) {
  h_29(state, unused, out_2387258635637315811);
}
void car_H_29(double *state, double *unused, double *out_5837104760454218068) {
  H_29(state, unused, out_5837104760454218068);
}
void car_h_28(double *state, double *unused, double *out_6553688541178969096) {
  h_28(state, unused, out_6553688541178969096);
}
void car_H_28(double *state, double *unused, double *out_7527240296185802974) {
  H_28(state, unused, out_7527240296185802974);
}
void car_h_31(double *state, double *unused, double *out_4313607262677950247) {
  h_31(state, unused, out_4313607262677950247);
}
void car_H_31(double *state, double *unused, double *out_6187351195748409754) {
  H_31(state, unused, out_6187351195748409754);
}
void car_predict(double *in_x, double *in_P, double *in_Q, double dt) {
  predict(in_x, in_P, in_Q, dt);
}
void car_set_rotational_inertia(double x) {
  set_rotational_inertia(x);
}
void car_set_center_to_front(double x) {
  set_center_to_front(x);
}
void car_set_center_to_rear(double x) {
  set_center_to_rear(x);
}
void car_set_stiffness_front(double x) {
  set_stiffness_front(x);
}
void car_set_stiffness_rear(double x) {
  set_stiffness_rear(x);
}
}

const EKF car = {
  .name = "car",
  .kinds = { 25, 24, 30, 26, 27, 29, 28, 31 },
  .feature_kinds = {  },
  .f_fun = car_f_fun,
  .F_fun = car_F_fun,
  .err_fun = car_err_fun,
  .inv_err_fun = car_inv_err_fun,
  .H_mod_fun = car_H_mod_fun,
  .predict = car_predict,
  .hs = {
    { 25, car_h_25 },
    { 24, car_h_24 },
    { 30, car_h_30 },
    { 26, car_h_26 },
    { 27, car_h_27 },
    { 29, car_h_29 },
    { 28, car_h_28 },
    { 31, car_h_31 },
  },
  .Hs = {
    { 25, car_H_25 },
    { 24, car_H_24 },
    { 30, car_H_30 },
    { 26, car_H_26 },
    { 27, car_H_27 },
    { 29, car_H_29 },
    { 28, car_H_28 },
    { 31, car_H_31 },
  },
  .updates = {
    { 25, car_update_25 },
    { 24, car_update_24 },
    { 30, car_update_30 },
    { 26, car_update_26 },
    { 27, car_update_27 },
    { 29, car_update_29 },
    { 28, car_update_28 },
    { 31, car_update_31 },
  },
  .Hes = {
  },
  .sets = {
    { "rotational_inertia", car_set_rotational_inertia },
    { "center_to_front", car_set_center_to_front },
    { "center_to_rear", car_set_center_to_rear },
    { "stiffness_front", car_set_stiffness_front },
    { "stiffness_rear", car_set_stiffness_rear },
  },
  .extra_routines = {
  },
};

ekf_lib_init(car)
