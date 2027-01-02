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
void err_fun(double *nom_x, double *delta_x, double *out_2568469634576261036) {
   out_2568469634576261036[0] = delta_x[0] + nom_x[0];
   out_2568469634576261036[1] = delta_x[1] + nom_x[1];
   out_2568469634576261036[2] = delta_x[2] + nom_x[2];
   out_2568469634576261036[3] = delta_x[3] + nom_x[3];
   out_2568469634576261036[4] = delta_x[4] + nom_x[4];
   out_2568469634576261036[5] = delta_x[5] + nom_x[5];
   out_2568469634576261036[6] = delta_x[6] + nom_x[6];
   out_2568469634576261036[7] = delta_x[7] + nom_x[7];
   out_2568469634576261036[8] = delta_x[8] + nom_x[8];
}
void inv_err_fun(double *nom_x, double *true_x, double *out_4592597527989175288) {
   out_4592597527989175288[0] = -nom_x[0] + true_x[0];
   out_4592597527989175288[1] = -nom_x[1] + true_x[1];
   out_4592597527989175288[2] = -nom_x[2] + true_x[2];
   out_4592597527989175288[3] = -nom_x[3] + true_x[3];
   out_4592597527989175288[4] = -nom_x[4] + true_x[4];
   out_4592597527989175288[5] = -nom_x[5] + true_x[5];
   out_4592597527989175288[6] = -nom_x[6] + true_x[6];
   out_4592597527989175288[7] = -nom_x[7] + true_x[7];
   out_4592597527989175288[8] = -nom_x[8] + true_x[8];
}
void H_mod_fun(double *state, double *out_2252593087849698555) {
   out_2252593087849698555[0] = 1.0;
   out_2252593087849698555[1] = 0.0;
   out_2252593087849698555[2] = 0.0;
   out_2252593087849698555[3] = 0.0;
   out_2252593087849698555[4] = 0.0;
   out_2252593087849698555[5] = 0.0;
   out_2252593087849698555[6] = 0.0;
   out_2252593087849698555[7] = 0.0;
   out_2252593087849698555[8] = 0.0;
   out_2252593087849698555[9] = 0.0;
   out_2252593087849698555[10] = 1.0;
   out_2252593087849698555[11] = 0.0;
   out_2252593087849698555[12] = 0.0;
   out_2252593087849698555[13] = 0.0;
   out_2252593087849698555[14] = 0.0;
   out_2252593087849698555[15] = 0.0;
   out_2252593087849698555[16] = 0.0;
   out_2252593087849698555[17] = 0.0;
   out_2252593087849698555[18] = 0.0;
   out_2252593087849698555[19] = 0.0;
   out_2252593087849698555[20] = 1.0;
   out_2252593087849698555[21] = 0.0;
   out_2252593087849698555[22] = 0.0;
   out_2252593087849698555[23] = 0.0;
   out_2252593087849698555[24] = 0.0;
   out_2252593087849698555[25] = 0.0;
   out_2252593087849698555[26] = 0.0;
   out_2252593087849698555[27] = 0.0;
   out_2252593087849698555[28] = 0.0;
   out_2252593087849698555[29] = 0.0;
   out_2252593087849698555[30] = 1.0;
   out_2252593087849698555[31] = 0.0;
   out_2252593087849698555[32] = 0.0;
   out_2252593087849698555[33] = 0.0;
   out_2252593087849698555[34] = 0.0;
   out_2252593087849698555[35] = 0.0;
   out_2252593087849698555[36] = 0.0;
   out_2252593087849698555[37] = 0.0;
   out_2252593087849698555[38] = 0.0;
   out_2252593087849698555[39] = 0.0;
   out_2252593087849698555[40] = 1.0;
   out_2252593087849698555[41] = 0.0;
   out_2252593087849698555[42] = 0.0;
   out_2252593087849698555[43] = 0.0;
   out_2252593087849698555[44] = 0.0;
   out_2252593087849698555[45] = 0.0;
   out_2252593087849698555[46] = 0.0;
   out_2252593087849698555[47] = 0.0;
   out_2252593087849698555[48] = 0.0;
   out_2252593087849698555[49] = 0.0;
   out_2252593087849698555[50] = 1.0;
   out_2252593087849698555[51] = 0.0;
   out_2252593087849698555[52] = 0.0;
   out_2252593087849698555[53] = 0.0;
   out_2252593087849698555[54] = 0.0;
   out_2252593087849698555[55] = 0.0;
   out_2252593087849698555[56] = 0.0;
   out_2252593087849698555[57] = 0.0;
   out_2252593087849698555[58] = 0.0;
   out_2252593087849698555[59] = 0.0;
   out_2252593087849698555[60] = 1.0;
   out_2252593087849698555[61] = 0.0;
   out_2252593087849698555[62] = 0.0;
   out_2252593087849698555[63] = 0.0;
   out_2252593087849698555[64] = 0.0;
   out_2252593087849698555[65] = 0.0;
   out_2252593087849698555[66] = 0.0;
   out_2252593087849698555[67] = 0.0;
   out_2252593087849698555[68] = 0.0;
   out_2252593087849698555[69] = 0.0;
   out_2252593087849698555[70] = 1.0;
   out_2252593087849698555[71] = 0.0;
   out_2252593087849698555[72] = 0.0;
   out_2252593087849698555[73] = 0.0;
   out_2252593087849698555[74] = 0.0;
   out_2252593087849698555[75] = 0.0;
   out_2252593087849698555[76] = 0.0;
   out_2252593087849698555[77] = 0.0;
   out_2252593087849698555[78] = 0.0;
   out_2252593087849698555[79] = 0.0;
   out_2252593087849698555[80] = 1.0;
}
void f_fun(double *state, double dt, double *out_9006423149315097870) {
   out_9006423149315097870[0] = state[0];
   out_9006423149315097870[1] = state[1];
   out_9006423149315097870[2] = state[2];
   out_9006423149315097870[3] = state[3];
   out_9006423149315097870[4] = state[4];
   out_9006423149315097870[5] = dt*(stiffness_front*(-state[2] - state[3] + state[7])*state[0]/state[1] + (-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/state[4] + ((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4])*state[6] - 9.8100000000000005*state[8]) + state[5];
   out_9006423149315097870[6] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*state[4])) + state[6];
   out_9006423149315097870[7] = state[7];
   out_9006423149315097870[8] = state[8];
}
void F_fun(double *state, double dt, double *out_806134515863177186) {
   out_806134515863177186[0] = 1;
   out_806134515863177186[1] = 0;
   out_806134515863177186[2] = 0;
   out_806134515863177186[3] = 0;
   out_806134515863177186[4] = 0;
   out_806134515863177186[5] = 0;
   out_806134515863177186[6] = 0;
   out_806134515863177186[7] = 0;
   out_806134515863177186[8] = 0;
   out_806134515863177186[9] = 0;
   out_806134515863177186[10] = 1;
   out_806134515863177186[11] = 0;
   out_806134515863177186[12] = 0;
   out_806134515863177186[13] = 0;
   out_806134515863177186[14] = 0;
   out_806134515863177186[15] = 0;
   out_806134515863177186[16] = 0;
   out_806134515863177186[17] = 0;
   out_806134515863177186[18] = 0;
   out_806134515863177186[19] = 0;
   out_806134515863177186[20] = 1;
   out_806134515863177186[21] = 0;
   out_806134515863177186[22] = 0;
   out_806134515863177186[23] = 0;
   out_806134515863177186[24] = 0;
   out_806134515863177186[25] = 0;
   out_806134515863177186[26] = 0;
   out_806134515863177186[27] = 0;
   out_806134515863177186[28] = 0;
   out_806134515863177186[29] = 0;
   out_806134515863177186[30] = 1;
   out_806134515863177186[31] = 0;
   out_806134515863177186[32] = 0;
   out_806134515863177186[33] = 0;
   out_806134515863177186[34] = 0;
   out_806134515863177186[35] = 0;
   out_806134515863177186[36] = 0;
   out_806134515863177186[37] = 0;
   out_806134515863177186[38] = 0;
   out_806134515863177186[39] = 0;
   out_806134515863177186[40] = 1;
   out_806134515863177186[41] = 0;
   out_806134515863177186[42] = 0;
   out_806134515863177186[43] = 0;
   out_806134515863177186[44] = 0;
   out_806134515863177186[45] = dt*(stiffness_front*(-state[2] - state[3] + state[7])/state[1] + (-stiffness_front - stiffness_rear)*state[5]/state[4] + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[6]/state[4]);
   out_806134515863177186[46] = -dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/pow(state[1], 2);
   out_806134515863177186[47] = -dt*stiffness_front*state[0]/state[1];
   out_806134515863177186[48] = -dt*stiffness_front*state[0]/state[1];
   out_806134515863177186[49] = dt*(-(-stiffness_front*state[0] - stiffness_rear*state[0])*state[5]/pow(state[4], 2) + (-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/pow(state[4], 2) - 1)*state[6]);
   out_806134515863177186[50] = dt*(-stiffness_front*state[0] - stiffness_rear*state[0])/state[4] + 1;
   out_806134515863177186[51] = dt*((-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/state[4] - state[4]);
   out_806134515863177186[52] = dt*stiffness_front*state[0]/state[1];
   out_806134515863177186[53] = -9.8100000000000005*dt;
   out_806134515863177186[54] = dt*(center_to_front*stiffness_front*(-state[2] - state[3] + state[7])/(rotational_inertia*state[1]) + (-center_to_front*stiffness_front + center_to_rear*stiffness_rear)*state[5]/(rotational_inertia*state[4]) + (-pow(center_to_front, 2)*stiffness_front - pow(center_to_rear, 2)*stiffness_rear)*state[6]/(rotational_inertia*state[4]));
   out_806134515863177186[55] = -center_to_front*dt*stiffness_front*(-state[2] - state[3] + state[7])*state[0]/(rotational_inertia*pow(state[1], 2));
   out_806134515863177186[56] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_806134515863177186[57] = -center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_806134515863177186[58] = dt*(-(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])*state[5]/(rotational_inertia*pow(state[4], 2)) - (-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])*state[6]/(rotational_inertia*pow(state[4], 2)));
   out_806134515863177186[59] = dt*(-center_to_front*stiffness_front*state[0] + center_to_rear*stiffness_rear*state[0])/(rotational_inertia*state[4]);
   out_806134515863177186[60] = dt*(-pow(center_to_front, 2)*stiffness_front*state[0] - pow(center_to_rear, 2)*stiffness_rear*state[0])/(rotational_inertia*state[4]) + 1;
   out_806134515863177186[61] = center_to_front*dt*stiffness_front*state[0]/(rotational_inertia*state[1]);
   out_806134515863177186[62] = 0;
   out_806134515863177186[63] = 0;
   out_806134515863177186[64] = 0;
   out_806134515863177186[65] = 0;
   out_806134515863177186[66] = 0;
   out_806134515863177186[67] = 0;
   out_806134515863177186[68] = 0;
   out_806134515863177186[69] = 0;
   out_806134515863177186[70] = 1;
   out_806134515863177186[71] = 0;
   out_806134515863177186[72] = 0;
   out_806134515863177186[73] = 0;
   out_806134515863177186[74] = 0;
   out_806134515863177186[75] = 0;
   out_806134515863177186[76] = 0;
   out_806134515863177186[77] = 0;
   out_806134515863177186[78] = 0;
   out_806134515863177186[79] = 0;
   out_806134515863177186[80] = 1;
}
void h_25(double *state, double *unused, double *out_4845106714256946703) {
   out_4845106714256946703[0] = state[6];
}
void H_25(double *state, double *unused, double *out_7000962759947615824) {
   out_7000962759947615824[0] = 0;
   out_7000962759947615824[1] = 0;
   out_7000962759947615824[2] = 0;
   out_7000962759947615824[3] = 0;
   out_7000962759947615824[4] = 0;
   out_7000962759947615824[5] = 0;
   out_7000962759947615824[6] = 1;
   out_7000962759947615824[7] = 0;
   out_7000962759947615824[8] = 0;
}
void h_24(double *state, double *unused, double *out_1109099115789082193) {
   out_1109099115789082193[0] = state[4];
   out_1109099115789082193[1] = state[5];
}
void H_24(double *state, double *unused, double *out_5634395682739158827) {
   out_5634395682739158827[0] = 0;
   out_5634395682739158827[1] = 0;
   out_5634395682739158827[2] = 0;
   out_5634395682739158827[3] = 0;
   out_5634395682739158827[4] = 1;
   out_5634395682739158827[5] = 0;
   out_5634395682739158827[6] = 0;
   out_5634395682739158827[7] = 0;
   out_5634395682739158827[8] = 0;
   out_5634395682739158827[9] = 0;
   out_5634395682739158827[10] = 0;
   out_5634395682739158827[11] = 0;
   out_5634395682739158827[12] = 0;
   out_5634395682739158827[13] = 0;
   out_5634395682739158827[14] = 1;
   out_5634395682739158827[15] = 0;
   out_5634395682739158827[16] = 0;
   out_5634395682739158827[17] = 0;
}
void h_30(double *state, double *unused, double *out_1925728512093404233) {
   out_1925728512093404233[0] = state[4];
}
void H_30(double *state, double *unused, double *out_6871623812804375754) {
   out_6871623812804375754[0] = 0;
   out_6871623812804375754[1] = 0;
   out_6871623812804375754[2] = 0;
   out_6871623812804375754[3] = 0;
   out_6871623812804375754[4] = 1;
   out_6871623812804375754[5] = 0;
   out_6871623812804375754[6] = 0;
   out_6871623812804375754[7] = 0;
   out_6871623812804375754[8] = 0;
}
void h_26(double *state, double *unused, double *out_235280677357723273) {
   out_235280677357723273[0] = state[7];
}
void H_26(double *state, double *unused, double *out_3259459441073559600) {
   out_3259459441073559600[0] = 0;
   out_3259459441073559600[1] = 0;
   out_3259459441073559600[2] = 0;
   out_3259459441073559600[3] = 0;
   out_3259459441073559600[4] = 0;
   out_3259459441073559600[5] = 0;
   out_3259459441073559600[6] = 0;
   out_3259459441073559600[7] = 1;
   out_3259459441073559600[8] = 0;
}
void h_27(double *state, double *unused, double *out_3677362913180804966) {
   out_3677362913180804966[0] = state[3];
}
void H_27(double *state, double *unused, double *out_4696860501003950843) {
   out_4696860501003950843[0] = 0;
   out_4696860501003950843[1] = 0;
   out_4696860501003950843[2] = 0;
   out_4696860501003950843[3] = 1;
   out_4696860501003950843[4] = 0;
   out_4696860501003950843[5] = 0;
   out_4696860501003950843[6] = 0;
   out_4696860501003950843[7] = 0;
   out_4696860501003950843[8] = 0;
}
void h_29(double *state, double *unused, double *out_8613933964688086521) {
   out_8613933964688086521[0] = state[1];
}
void H_29(double *state, double *unused, double *out_7381855157118767938) {
   out_7381855157118767938[0] = 0;
   out_7381855157118767938[1] = 1;
   out_7381855157118767938[2] = 0;
   out_7381855157118767938[3] = 0;
   out_7381855157118767938[4] = 0;
   out_7381855157118767938[5] = 0;
   out_7381855157118767938[6] = 0;
   out_7381855157118767938[7] = 0;
   out_7381855157118767938[8] = 0;
}
void h_28(double *state, double *unused, double *out_8903270129016129913) {
   out_8903270129016129913[0] = state[0];
}
void H_28(double *state, double *unused, double *out_4947128045699726061) {
   out_4947128045699726061[0] = 1;
   out_4947128045699726061[1] = 0;
   out_4947128045699726061[2] = 0;
   out_4947128045699726061[3] = 0;
   out_4947128045699726061[4] = 0;
   out_4947128045699726061[5] = 0;
   out_4947128045699726061[6] = 0;
   out_4947128045699726061[7] = 0;
   out_4947128045699726061[8] = 0;
}
void h_31(double *state, double *unused, double *out_6438954902340631762) {
   out_6438954902340631762[0] = state[8];
}
void H_31(double *state, double *unused, double *out_7031608721824576252) {
   out_7031608721824576252[0] = 0;
   out_7031608721824576252[1] = 0;
   out_7031608721824576252[2] = 0;
   out_7031608721824576252[3] = 0;
   out_7031608721824576252[4] = 0;
   out_7031608721824576252[5] = 0;
   out_7031608721824576252[6] = 0;
   out_7031608721824576252[7] = 0;
   out_7031608721824576252[8] = 1;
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
void car_err_fun(double *nom_x, double *delta_x, double *out_2568469634576261036) {
  err_fun(nom_x, delta_x, out_2568469634576261036);
}
void car_inv_err_fun(double *nom_x, double *true_x, double *out_4592597527989175288) {
  inv_err_fun(nom_x, true_x, out_4592597527989175288);
}
void car_H_mod_fun(double *state, double *out_2252593087849698555) {
  H_mod_fun(state, out_2252593087849698555);
}
void car_f_fun(double *state, double dt, double *out_9006423149315097870) {
  f_fun(state,  dt, out_9006423149315097870);
}
void car_F_fun(double *state, double dt, double *out_806134515863177186) {
  F_fun(state,  dt, out_806134515863177186);
}
void car_h_25(double *state, double *unused, double *out_4845106714256946703) {
  h_25(state, unused, out_4845106714256946703);
}
void car_H_25(double *state, double *unused, double *out_7000962759947615824) {
  H_25(state, unused, out_7000962759947615824);
}
void car_h_24(double *state, double *unused, double *out_1109099115789082193) {
  h_24(state, unused, out_1109099115789082193);
}
void car_H_24(double *state, double *unused, double *out_5634395682739158827) {
  H_24(state, unused, out_5634395682739158827);
}
void car_h_30(double *state, double *unused, double *out_1925728512093404233) {
  h_30(state, unused, out_1925728512093404233);
}
void car_H_30(double *state, double *unused, double *out_6871623812804375754) {
  H_30(state, unused, out_6871623812804375754);
}
void car_h_26(double *state, double *unused, double *out_235280677357723273) {
  h_26(state, unused, out_235280677357723273);
}
void car_H_26(double *state, double *unused, double *out_3259459441073559600) {
  H_26(state, unused, out_3259459441073559600);
}
void car_h_27(double *state, double *unused, double *out_3677362913180804966) {
  h_27(state, unused, out_3677362913180804966);
}
void car_H_27(double *state, double *unused, double *out_4696860501003950843) {
  H_27(state, unused, out_4696860501003950843);
}
void car_h_29(double *state, double *unused, double *out_8613933964688086521) {
  h_29(state, unused, out_8613933964688086521);
}
void car_H_29(double *state, double *unused, double *out_7381855157118767938) {
  H_29(state, unused, out_7381855157118767938);
}
void car_h_28(double *state, double *unused, double *out_8903270129016129913) {
  h_28(state, unused, out_8903270129016129913);
}
void car_H_28(double *state, double *unused, double *out_4947128045699726061) {
  H_28(state, unused, out_4947128045699726061);
}
void car_h_31(double *state, double *unused, double *out_6438954902340631762) {
  h_31(state, unused, out_6438954902340631762);
}
void car_H_31(double *state, double *unused, double *out_7031608721824576252) {
  H_31(state, unused, out_7031608721824576252);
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
