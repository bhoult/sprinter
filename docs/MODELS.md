# Models

What lies in `public/assets/models`: width x depth x height in metres, y up, front towards +z. `index.json` there has the rest: anchor, colours that can be changed, lamps. Furniture (`v_*`) and its cut lists come from the same scripts, see [VAN-KIT.md](VAN-KIT.md); the vans (`van_*`) from `assets-src/van/van.py`; the people and the dog (`p_*`) from `assets-src/people`.

**awning**: v_awning_300 (3.00 x 2.30 x 2.45), v_awning_case_300 (3.00 x 0.13 x 0.14)

**bathroom**: v_basin_80 (0.80 x 0.80 x 0.03), v_bath_80 (0.80 x 0.66 x 1.90), v_shower_rain (0.77 x 0.71 x 1.90), v_toilet_box (0.46 x 0.44 x 0.89)

**bed**: v_bed_cross_135 (1.35 x 1.70 x 1.25), v_bed_cross_135_low (1.36 x 1.70 x 0.96), v_bed_side_70 (1.90 x 0.70 x 0.92), v_bunks_70 (1.80 x 0.70 x 1.75), v_bed_side_64 (1.90 x 0.64 x 0.93)

**carrier**: v_carrier_bike (1.75 x 0.50 x 1.05), v_carrier_box (0.80 x 0.35 x 0.62), v_ladder_rear (0.37 x 0.10 x 1.75)

**decor**: plant_small_a (0.13 x 0.14 x 0.21), xmas_tree (0.83 x 0.87 x 1.48), xmas_tree_in (0.86 x 0.85 x 1.87), xmas_wreath (0.58 x 0.15 x 0.63)

**desk**: v_desk_110 (1.10 x 0.46 x 0.76)

**energy**: v_electric_80 (0.80 x 0.42 x 0.62), v_heater_vent (0.12 x 0.05 x 0.12), v_power_station (0.46 x 0.31 x 1.00)

**kitchen**: c_boards (0.33 x 0.12 x 0.42), c_kettle (0.31 x 0.17 x 0.20), c_mugs (0.31 x 0.18 x 0.20), v_base_60 (0.60 x 0.50 x 0.91), v_cool_box (0.60 x 0.36 x 0.40), v_fridge_55 (0.55 x 0.52 x 0.91), v_galley_120 (1.20 x 0.50 x 1.05), v_galley_160 (1.60 x 0.52 x 1.06), v_galley_90 (0.90 x 0.50 x 1.11), v_tall_fridge_60 (0.60 x 0.55 x 1.90)

**lighting**: downlight (0.09 x 0.09 x 0.01), v_lantern_puck (0.07 x 0.07 x 0.01)

**other**: jetty (2.54 x 6.36 x 4.64)

**outdoor**: doormat (0.75 x 0.45 x 0.02), hammock (3.53 x 1.28 x 1.31), string_pole (0.60 x 0.56 x 2.56), v_camp_set (1.60 x 1.20 x 0.84)

**people**: p_lab (0.50 x 1.12 x 0.81), p_short (0.46 x 0.73 x 2.06), p_tall (0.62 x 0.85 x 2.35)

**roof**: v_ac_roof (0.98 x 0.66 x 0.23), v_deck_120 (1.20 x 1.30 x 0.03), v_dish_flat (0.59 x 0.38 x 0.04), v_fan (0.42 x 0.42 x 0.03), v_fan_out (0.60 x 0.48 x 0.20), v_rack_300 (3.00 x 1.36 x 0.16), v_rack_400 (4.00 x 1.36 x 0.16), v_solar_175 (1.48 x 0.67 x 0.04), v_solar_430 (1.72 x 1.13 x 0.03)

**seating**: v_beanbag (0.88 x 0.87 x 0.73), v_bench_belt (0.90 x 0.58 x 1.18), v_bench_side_180 (1.80 x 0.55 x 0.83), v_couch_bed_190 (1.90 x 0.72 x 0.86), v_platform_187 (1.72 x 1.08 x 0.90), v_seat_cab (0.54 x 0.60 x 1.19), v_sofa_bed_120 (1.20 x 1.60 x 0.77)

**sport**: v_skis (1.81 x 0.31 x 0.30), v_surfboards (2.10 x 0.55 x 0.30)

**stairs**: v_step_2 (0.62 x 0.52 x 0.49), v_step_3 (0.62 x 0.78 x 0.61)

**storage**: v_bench_work_150 (1.50 x 0.50 x 1.04), v_dog_bed_80 (0.80 x 0.55 x 0.22), v_garage_slide (1.15 x 1.05 x 0.34), v_gear_net_90 (0.90 x 0.21 x 0.60), v_hang_bins_90 (0.90 x 0.20 x 0.78), v_hang_shelf_35 (0.35 x 0.33 x 1.20), v_over_120 (1.20 x 0.30 x 0.34), v_over_60 (0.60 x 0.30 x 0.34), v_over_90 (0.90 x 0.30 x 0.34), v_over_open_90 (0.90 x 0.26 x 0.34), v_pantry_45 (0.45 x 0.50 x 1.90), v_wardrobe_60 (0.60 x 0.50 x 1.90)

**table**: v_table_lagun (0.62 x 0.50 x 0.48), v_table_post (0.70 x 0.62 x 0.72), v_table_lagun_38 (0.38 x 0.54 x 0.48)

**textile**: throw_folded (0.48 x 0.33 x 0.06), v_curtain_cab (1.55 x 0.08 x 1.44)

**van**: van_cab_1_h (1.87 x 1.59 x 1.88), van_cab_1_s (1.87 x 1.59 x 1.66), van_cab_2_h (1.93 x 1.46 x 1.96), van_cab_2_s (1.93 x 1.46 x 1.68), van_cab_2_x (1.93 x 1.46 x 2.12), van_cab_3_h (1.96 x 1.49 x 1.97), van_cab_3_s (1.96 x 1.49 x 1.69), van_cab_3_x (1.96 x 1.49 x 2.11), van_ncv3-128-h (2.43 x 5.33 x 2.60), van_ncv3-128-s (2.43 x 5.33 x 2.31), van_ncv3-144-h (2.43 x 6.01 x 2.60), van_ncv3-144-h4 (2.43 x 6.01 x 2.60), van_ncv3-144-s (2.43 x 6.01 x 2.31), van_ncv3-144-sx (2.43 x 5.99 x 2.84), van_ncv3-170-h (2.43 x 7.05 x 2.60), van_ncv3-170-x (2.43 x 7.05 x 2.83), van_ncv3-170e-h (2.43 x 7.44 x 2.60), van_ncv3-170e-xd (2.43 x 7.44 x 2.83), van_t1n-118-h (2.33 x 5.02 x 2.49), van_t1n-118-s (2.33 x 5.02 x 2.27), van_t1n-140-h (2.33 x 5.73 x 2.49), van_t1n-140-s (2.33 x 5.73 x 2.27), van_t1n-158-h (2.33 x 6.70 x 2.49), van_t1n-158-hd (2.33 x 6.70 x 2.49), van_vs30-128-s (2.35 x 5.34 x 2.31), van_vs30-144-h (2.35 x 6.01 x 2.60), van_vs30-144-h-min (2.35 x 6.01 x 2.60), van_vs30-144-h-min2 (2.35 x 6.01 x 2.60), van_vs30-144-h4 (2.35 x 6.01 x 2.60), van_vs30-144-s (2.35 x 6.01 x 2.31), van_vs30-144-s4 (2.35 x 6.01 x 2.31), van_vs30-154-h (2.35 x 6.01 x 2.60), van_vs30-154-s (2.35 x 6.01 x 2.31), van_vs30-170-e (2.35 x 7.04 x 2.60), van_vs30-170-h (2.35 x 7.04 x 2.60), van_vs30-170-h4 (2.35 x 7.04 x 2.60), van_vs30-170-x (2.35 x 7.04 x 2.83), van_vs30-170-x4 (2.35 x 7.04 x 2.83), van_vs30-170e-h (2.35 x 7.44 x 2.60), van_vs30-170e-h4 (2.35 x 7.44 x 2.60), van_vs30-170e-hd (2.35 x 7.44 x 2.60), van_vs30-170e-x (2.35 x 7.44 x 2.83), van_wheel_mud (0.25 x 0.79 x 0.79), van_wheel_road (0.25 x 0.78 x 0.78), van_wheel_steel (0.25 x 0.78 x 0.78), van_wheel_trail (0.25 x 0.77 x 0.77)

**water**: v_outdoor_shower (0.20 x 0.12 x 0.30), v_tank_80 (0.90 x 0.36 x 0.42), v_water_box (0.80 x 0.46 x 0.28)
