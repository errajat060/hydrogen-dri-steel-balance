function result = dri_balance(overrides)
%DRI_BALANCE Illustrative hematite reduction and electricity per batch.
% Pass a scalar struct containing any input fields to override defaults.
    inputs = struct( ...
        'ore_kg', 1000.0, ...
        'hematite_fraction', 0.95, ...
        'conversion', 0.90, ...
        'hydrogen_utilization', 0.70, ...
        'electrolysis_kwh_per_kg_h2', 50.0, ...
        'heat_kwh_per_kg_ore', 0.60, ...
        'heater_efficiency', 0.90);
    if nargin > 0
        if ~isstruct(overrides) || ~isscalar(overrides)
            error('dri_balance:InvalidInput', 'Inputs must be a scalar struct.');
        end
        names = fieldnames(overrides);
        for i = 1:numel(names)
            name = names{i};
            if ~isfield(inputs, name)
                error('dri_balance:InvalidInput', 'Unknown input: %s', name);
            end
            inputs.(name) = overrides.(name);
        end
    end
    names = fieldnames(inputs);
    for i = 1:numel(names)
        name = names{i};
        value = inputs.(name);
        if ~isnumeric(value) || ~isreal(value) || ~isscalar(value) ...
                || isnan(value) || isinf(value)
            error('dri_balance:InvalidInput', '%s must be a finite real scalar.', name);
        end
    end
    if inputs.ore_kg < 0 || inputs.electrolysis_kwh_per_kg_h2 < 0 ...
            || inputs.heat_kwh_per_kg_ore < 0
        error('dri_balance:InvalidInput', 'Mass and energy inputs must be nonnegative.');
    end
    if inputs.hematite_fraction < 0 || inputs.hematite_fraction > 1 ...
            || inputs.conversion < 0 || inputs.conversion > 1
        error('dri_balance:InvalidInput', 'Fractions must be between 0 and 1.');
    end
    if inputs.hydrogen_utilization <= 0 || inputs.hydrogen_utilization > 1 ...
            || inputs.heater_efficiency <= 0 || inputs.heater_efficiency > 1
        error('dri_balance:InvalidInput', 'Utilization and efficiency must be in (0, 1].');
    end

    fe = 55.845;
    oxygen = 15.999;
    hydrogen = 1.008;
    hematite_molar_mass = 2 * fe + 3 * oxygen;
    hydrogen_molar_mass = 2 * hydrogen;
    water_molar_mass = 2 * hydrogen + oxygen;
    hematite_kg = inputs.ore_kg * inputs.hematite_fraction;
    reacted_kmol = hematite_kg * inputs.conversion / hematite_molar_mass;
    hydrogen_reacted_kg = 3 * reacted_kmol * hydrogen_molar_mass;
    hydrogen_feed_kg = hydrogen_reacted_kg / inputs.hydrogen_utilization;
    delivered_heat_kwh = inputs.ore_kg * inputs.heat_kwh_per_kg_ore;
    electrolysis_kwh = hydrogen_feed_kg * inputs.electrolysis_kwh_per_kg_h2;
    heater_kwh = delivered_heat_kwh / inputs.heater_efficiency;
    result = struct( ...
        'iron_kg', 2 * reacted_kmol * fe, ...
        'unreacted_hematite_kg', hematite_kg * (1 - inputs.conversion), ...
        'gangue_kg', inputs.ore_kg - hematite_kg, ...
        'hydrogen_reacted_kg', hydrogen_reacted_kg, ...
        'hydrogen_feed_kg', hydrogen_feed_kg, ...
        'hydrogen_out_kg', hydrogen_feed_kg - hydrogen_reacted_kg, ...
        'water_product_kg', 3 * reacted_kmol * water_molar_mass, ...
        'electrolysis_electricity_kwh', electrolysis_kwh, ...
        'delivered_heat_kwh', delivered_heat_kwh, ...
        'heater_electricity_kwh', heater_kwh, ...
        'total_electricity_kwh', electrolysis_kwh + heater_kwh, ...
        'hydrogen_feed_lhv_kwh', hydrogen_feed_kg * 33.33);
    values = cell2mat(struct2cell(result));
    if any(isnan(values) | isinf(values))
        error('dri_balance:NumericalRange', 'Calculation exceeds the finite numerical range.');
    end
end
