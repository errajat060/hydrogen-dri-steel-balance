function verify_balance
%VERIFY_BALANCE Compare MATLAB with Python for the default and edge cases.
    command = "python3 -c 'import json; from dataclasses import asdict; from dri_balance import Inputs, calculate; cases=[{},dict(conversion=0),dict(ore_kg=0),dict(hematite_fraction=1,conversion=1,hydrogen_utilization=1),dict(ore_kg=250,hematite_fraction=0.8,conversion=0.5,hydrogen_utilization=0.4,heater_efficiency=1)]; print(json.dumps([asdict(calculate(Inputs(**case))) for case in cases]))'";
    [status, output] = system(command);
    assert(status == 0, 'Python reference failed: %s', output);
    expected = jsondecode(output);
    cases = {struct(), struct('conversion', 0), struct('ore_kg', 0), ...
        struct('hematite_fraction', 1, 'conversion', 1, 'hydrogen_utilization', 1), ...
        struct('ore_kg', 250, 'hematite_fraction', 0.8, 'conversion', 0.5, ...
               'hydrogen_utilization', 0.4, 'heater_efficiency', 1)};
    for i = 1:numel(cases)
        actual = dri_balance(cases{i});
        names = fieldnames(actual);
        assert(isequal(sort(names), sort(fieldnames(expected(i)))), ...
            'Output fields differ for case %d.', i);
        for j = 1:numel(names)
            name = names{j};
            a = actual.(name);
            b = expected(i).(name);
            assert(abs(a - b) <= 1e-10 * max(1, abs(b)), ...
                'Case %d, %s: MATLAB %.15g, Python %.15g', i, name, a, b);
        end
    end
    bad_cases = {struct('conversion', NaN), struct('hydrogen_utilization', 0), ...
        struct('heater_efficiency', 1.1), struct('ore_kg', 1e308), ...
        struct('unknown', 1)};
    for i = 1:numel(bad_cases)
        rejected = false;
        try
            dri_balance(bad_cases{i});
        catch exception
            rejected = startsWith(exception.identifier, 'dri_balance:');
        end
        assert(rejected, 'Invalid input case %d was not rejected.', i);
    end
    fprintf('MATLAB and Python agree on %d cases; %d invalid inputs rejected.\n', ...
        numel(cases), numel(bad_cases));
    disp(dri_balance());
end
