# RH_ATOM_07 — Integral / Composite / Future Probe

## Core question
If derivatives are traces of lower structures, what is their opposite? We test the anti-derivative / integral direction in the normalized RH atom.

## Main formal answer
Derivatives act as downscale/high-pass operators: mode k is weighted by (kπ)^r. Integrals act as upscale/low-pass operators: mode k is weighted by (kπ)^r with r<0, suppressing high modes and preserving the global body/mass.

## Operator scale ladder
 operator_order_r  mean_k_center  median_k_center  mean_effective_scale_1_over_k  median_effective_scale_1_over_k  mean_low_k1_to_k5_energy_frac  mean_high_k6plus_energy_frac  mean_effective_modes_entropy  median_top_mode  p05_top_mode  p95_top_mode             interpretation
               -4       1.000024         1.000011                       0.999976                         1.000000                   1.000000e+00                  2.833293e-12                      1.000261              1.0           1.0           1.0 integral/upscale/composite
               -3       1.000097         1.000045                       0.999903                         1.000000                   1.000000e+00                  1.114195e-10                      1.000923              1.0           1.0           1.0 integral/upscale/composite
               -2       1.000401         1.000206                       0.999599                         1.000000                   1.000000e+00                  4.525330e-09                      1.003231              1.0           1.0           1.0 integral/upscale/composite
               -1       1.001718         1.000956                       0.998289                         1.000000                   9.999998e-01                  1.926669e-07                      1.011330              1.0           1.0           1.0 integral/upscale/composite
                0       1.007984         1.004988                       0.992154                         1.000000                   9.999912e-01                  8.836855e-06                      1.040767              1.0           1.0           1.0                    surface
                1       1.045525         1.030979                       0.958078                         1.000000                   9.995347e-01                  4.653333e-04                      1.161823              1.0           1.0           1.0       derivative/downscale
                2       1.707833         1.567365                       0.645121                         1.000000                   9.667523e-01                  3.324774e-02                      2.088155              1.0           1.0           1.0       derivative/downscale
                3      18.444163        17.854559                       0.059866                         1.000000                   2.621443e-01                  7.378557e-01                     22.647869              1.0           1.0          39.0       derivative/downscale
                4      30.768894        30.606666                       0.032749                         0.025641                   4.210944e-03                  9.957891e-01                     17.169553             39.0          33.0          40.0       derivative/downscale
                5      33.965698        34.011132                       0.029512                         0.025641                   7.765002e-05                  9.999223e-01                     11.870222             39.0          39.0          40.0       derivative/downscale
                6      35.532610        35.649349                       0.028172                         0.025641                   1.568736e-06                  9.999984e-01                      9.080662             39.0          39.0          40.0       derivative/downscale
                7      36.465048        36.626610                       0.027438                         0.025641                   3.126590e-08                  1.000000e+00                      7.372790             39.0          39.0          40.0       derivative/downscale
                8      37.082796        37.208547                       0.026975                         0.025641                   6.073397e-10                  1.000000e+00                      6.224450             39.0          39.0          40.0       derivative/downscale

## Prediction probe: does a single atom contain visible coherence of the next/composite transition?
Blocked 5-fold Ridge tests. `mae_gain_frac` is improvement over mean baseline.

                     target            feature_group   n      mae  baseline_mae  mae_gain_frac        r2  n_features
future3_mean_delta_residual    all_current_plus_past 529 0.069879      0.108202       0.354176  0.578014          15
future3_mean_delta_residual            surface_value 534 0.071056      0.107662       0.340011  0.549753           7
future3_mean_delta_residual integral_plus_derivative 534 0.072901      0.107662       0.322870  0.530684          12
future3_mean_delta_residual            integral_only 534 0.074576      0.107662       0.307309  0.511292          14
future3_mean_delta_residual        derivative_handle 534 0.085901      0.107662       0.202120  0.352932           6
future3_mean_delta_residual       past_block_context 521 0.108206      0.108863       0.006031 -0.001607           5
future5_mean_delta_residual            surface_value 532 0.038520      0.054088       0.287821  0.505831           7
future5_mean_delta_residual    all_current_plus_past 527 0.040884      0.054444       0.249068  0.448049          15
future5_mean_delta_residual integral_plus_derivative 532 0.041043      0.054088       0.241167  0.438780          12
future5_mean_delta_residual            integral_only 532 0.041110      0.054088       0.239936  0.433818          14
future5_mean_delta_residual        derivative_handle 532 0.047065      0.054088       0.129847  0.251392           6
future5_mean_delta_residual       past_block_context 519 0.053165      0.054307       0.021028  0.046938           5
future8_mean_delta_residual            surface_value 529 0.025965      0.034098       0.238527  0.435629           7
future8_mean_delta_residual            integral_only 529 0.026374      0.034098       0.226524  0.427352          14
future8_mean_delta_residual    all_current_plus_past 524 0.027543      0.034183       0.194249  0.369392          15
future8_mean_delta_residual integral_plus_derivative 529 0.027901      0.034098       0.181751  0.347126          12
future8_mean_delta_residual        derivative_handle 529 0.030922      0.034098       0.093134  0.189966           6
future8_mean_delta_residual       past_block_context 516 0.036052      0.034145      -0.055856 -0.125584           5
        next_delta_residual            surface_value 536 0.117211      0.301488       0.611224  0.844333           7
        next_delta_residual            integral_only 536 0.156660      0.301488       0.480375  0.730195          14
        next_delta_residual    all_current_plus_past 531 0.165425      0.302232       0.452656  0.674506          15
        next_delta_residual integral_plus_derivative 536 0.175162      0.301488       0.419009  0.617082          12
        next_delta_residual        derivative_handle 536 0.218433      0.301488       0.275483  0.454273           6
        next_delta_residual       past_block_context 523 0.303713      0.302048      -0.005510 -0.001820           5
             next_dome_beta    all_current_plus_past 531 0.204752      0.367201       0.442398  0.675760          15
             next_dome_beta integral_plus_derivative 536 0.210403      0.365453       0.424267  0.649924          12
             next_dome_beta            surface_value 536 0.211904      0.365453       0.420162  0.656141           7
             next_dome_beta        derivative_handle 536 0.282730      0.365453       0.226358  0.390554           6
             next_dome_beta            integral_only 536 0.288760      0.365453       0.209857  0.374809          14
             next_dome_beta       past_block_context 523 0.340952      0.369250       0.076635  0.141324           5
               next_log_amp            surface_value 536 0.143578      0.671677       0.786240  0.945134           7
               next_log_amp    all_current_plus_past 531 0.283759      0.674309       0.579185  0.795385          15
               next_log_amp integral_plus_derivative 536 0.313290      0.671677       0.533571  0.737057          12
               next_log_amp            integral_only 536 0.338328      0.671677       0.496293  0.764692          14
               next_log_amp        derivative_handle 536 0.395446      0.671677       0.411255  0.653884           6
               next_log_amp       past_block_context 523 0.648343      0.675184       0.039753  0.074186           5

## Strong correlations involving integral/composite features
             target                          feature      corr  abs_corr   n
       next_log_amp                     int_mass_q90  0.864600  0.864600 536
       next_log_amp                    int_moment_x6  0.854154  0.854154 536
       next_log_amp                    int_moment_x5  0.848825  0.848825 536
       next_log_amp                     int_mass_q75  0.846128  0.846128 536
       next_log_amp                    int_moment_x4  0.840725  0.840725 536
       next_log_amp                    int_moment_x3  0.828074  0.828074 536
       next_log_amp                    int_moment_x2  0.807662  0.807662 536
next_delta_residual                     int_mass_q90  0.801530  0.801530 536
next_delta_residual                    int_moment_x6  0.790278  0.790278 536
next_delta_residual                    int_moment_x5  0.779658  0.779658 536
       next_log_amp                     int_skewness -0.775972  0.775972 536
       next_log_amp                     int_mass_q50  0.775553  0.775553 536
       next_log_amp                       centroid_x  0.773551  0.773551 536
       next_log_amp                    int_moment_x1  0.773508  0.773508 536
       next_log_amp              int_right_mass_frac  0.771764  0.771764 536
       next_log_amp              int_balance_LminusR -0.771764  0.771764 536
       next_log_amp               int_left_mass_frac -0.771764  0.771764 536
next_delta_residual                     int_mass_q75  0.767023  0.767023 536
       next_log_amp                    dome_beta_rs1  0.766894  0.766894 536
next_delta_residual                    int_moment_x4  0.765158  0.765158 536
       next_log_amp endpoint_momentum_log_ratio_calc  0.763298  0.763298 536
next_delta_residual                    int_moment_x3  0.744679  0.744679 536
next_delta_residual                    int_moment_x2  0.714617  0.714617 536
next_delta_residual                     int_skewness -0.676502  0.676502 536
next_delta_residual                     int_mass_q50  0.672647  0.672647 536
next_delta_residual                       centroid_x  0.668660  0.668660 536
next_delta_residual                    int_moment_x1  0.668586  0.668586 536
next_delta_residual              int_right_mass_frac  0.665685  0.665685 536
next_delta_residual               int_left_mass_frac -0.665685  0.665685 536
next_delta_residual              int_balance_LminusR -0.665685  0.665685 536

## Interpretation
- Derivative memory = lower structure: endpoint jets, high modes, micro-scale.
- Integral memory = higher/composite structure: mass, area, low modes, block participation.
- The opposite of derivative is not simply the integral as an algebraic inverse. In the atom it is the movement toward a larger coherent object.
- A current atom shows traces of admissible future continuation statistically, but this is not physical causation or prophecy. It is grammar: a local body is constrained by the composite stream in which it participates.
- There is still another direction: membrane/orientation. Left/right, inhale/exhale, parity/fase decide how scale is read.
