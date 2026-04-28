class DGAAnalyzer:
    """
    Dissolved Gas Analysis for transformer oil.
    Input: dict with gas concentrations in ppm (e.g., {'H2': 50, 'CH4': 20, ...})
    Supports basic fault detection using key gases, ratios, and thresholds.
    """
    def __init__(self, gases: dict):
        # Standard gases (add more if needed)
        self.gases = {
            'H2': gases.get('H2', 0),
            'CH4': gases.get('CH4', 0),
            'C2H6': gases.get('C2H6', 0),
            'C2H4': gases.get('C2H4', 0),
            'C2H2': gases.get('C2H2', 0),
            'CO': gases.get('CO', 0),
            'CO2': gases.get('CO2', 0),
            # Add others like O2, N2 if relevant
        }
        self.total_hydrocarbons = self.gases['CH4'] + self.gases['C2H6'] + self.gases['C2H4'] + self.gases['C2H2']

    def is_valid_for_analysis(self):
        """Basic check: enough gas for reliable diagnosis (from text logic)"""
        if self.total_hydrocarbons < 10 or self.gases['H2'] < 20:
            return False, "Gas levels too low → normal or no significant fault"
        return True, ""

    def key_gas_diagnosis(self):
        """Simple key gas method"""
        dominant = max(self.gases, key=self.gases.get)
        if self.gases['C2H2'] > 10 and self.gases['C2H2'] > self.gases['C2H4']:
            return "High-energy arcing / discharge (D2)"
        if self.gases['C2H4'] > 100 and self.gases['C2H4'] > self.gases['C2H6']:
            return "High-temperature thermal fault (>700°C)"
        if self.gases['CH4'] > 50 and self.gases['CH4'] > self.gases['H2'] * 0.1:
            return "Low/medium thermal fault or PD"
        if self.gases['H2'] > 100 and self.total_hydrocarbons < 50:
            return "Partial discharge (PD)"
        if self.gases['CO'] > 500 or self.gases['CO2'] > 5000:
            return "Cellulose degradation / hot metal"
        return "No clear dominant key gas → check ratios or trend"

    def rogers_like_ratios(self):
        """Simplified Rogers-style ratios (adapt thresholds from IEEE/IEC)"""
        ratios = {}
        if self.gases['H2'] > 0:
            ratios['CH4_H2'] = self.gases['CH4'] / self.gases['H2']
        if self.gases['C2H4'] > 0:
            ratios['C2H2_C2H4'] = self.gases['C2H2'] / self.gases['C2H4']
        if self.gases['C2H6'] > 0:
            ratios['C2H4_C2H6'] = self.gases['C2H4'] / self.gases['C2H6']

        diagnosis = []
        if ratios.get('C2H2_C2H4', 0) > 1:
            diagnosis.append("Possible arcing/discharge")
        if ratios.get('CH4_H2', 0) > 1:
            diagnosis.append("Thermal fault likely")
        if ratios.get('C2H4_C2H6', 0) > 1:
            diagnosis.append("High-temperature overheating")

        return ratios, " + ".join(diagnosis) if diagnosis else "Normal or low severity"

    def suggest_analysis(self):
        valid, msg = self.is_valid_for_analysis()
        if not valid:
            return msg

        key_diagnosis = self.key_gas_diagnosis()
        ratios, ratio_diag = self.rogers_like_ratios()

        result = f"""
DGA Analysis Summary:
- Gases: {self.gases}
- Key Gas Suggestion: {key_diagnosis}
- Ratios: {ratios}
- Ratio Suggestion: {ratio_diag}

Recommended Action:
- Compare with previous samples (trending is key!)
- If gases rising fast → further investigation (e.g., Duval Triangle, electrical tests).
- Possible fault: {key_diagnosis} / {ratio_diag}
"""
        return result.strip()

# Example usage:
sample = {'H2': 150, 'CH4': 40, 'C2H6': 20, 'C2H4': 80, 'C2H2': 5, 'CO': 300, 'CO2': 4000}
analyzer = DGAAnalyzer(sample)
print(analyzer.suggest_analysis())

## pages 122 to 126

class DGAAnalyzer:
    def __init__(self, gases: dict):
        self.gases = {
            'H2': gases.get('H2', 0),
            'CH4': gases.get('CH4', 0),
            'C2H6': gases.get('C2H6', 0),
            'C2H4': gases.get('C2H4', 0),
            'C2H2': gases.get('C2H2', 0),
            'CO': gases.get('CO', 0),
            'CO2': gases.get('CO2', 0),
        }
        self.tdcg = (self.gases['H2'] + self.gases['CH4'] + self.gases['C2H6'] +
                     self.gases['C2H4'] + self.gases['C2H2'])

    def ieee_condition(self):
        """IEEE C57.104-2008 style conditions (approximate from common tables)"""
        if self.tdcg <= 720:
            cond = 1
            desc = "Condition 1: Normal operation"
        elif self.tdcg <= 1920:
            cond = 2
            desc = "Condition 2: Greater than normal - Investigate individual gases"
        elif self.tdcg <= 4630:
            cond = 3
            desc = "Condition 3: High decomposition - Urgent investigation, frequent sampling"
        else:
            cond = 4
            desc = "Condition 4: Severe - High risk, consider removal from service"

        # Check individual gases for escalation
        individual_high = any([
            self.gases['H2'] > 700,
            self.gases['CH4'] > 400,
            self.gases['C2H6'] > 150,
            self.gases['C2H4'] > 200,
            self.gases['C2H2'] > 80,
            self.gases['CO'] > 1400,
            self.gases['CO2'] > 10000,
        ])
        if individual_high and cond < 4:
            desc += " (individual gas exceeds severe limit → escalate)"

        return cond, desc, self.tdcg

    def suggest_analysis(self):
        cond, desc, tdcg = self.ieee_condition()

        result = f"""
DGA IEEE Condition Analysis (approx. C57.104-2008):
- TDCG: {tdcg} ppm
- Condition: {cond} → {desc}

Key Gases:
- H₂: {self.gases['H2']} ppm
- CH₄: {self.gases['CH4']} ppm
- C₂H₆: {self.gases['C2H6']} ppm
- C₂H₄: {self.gases['C2H4']} ppm
- C₂H₂: {self.gases['C2H2']} ppm
- CO: {self.gases['CO']} ppm
- CO₂: {self.gases['CO2']} ppm

Next Steps:
- If Condition ≥2: Calculate ratios (Rogers/IEC), check trends/rate of increase.
- High C₂H₂ → possible arcing (D1/D2).
- High C₂H₄ → thermal fault (T2/T3).
- High CO/CO₂ → cellulose issue.
- Always trend over time!
"""
        return result.strip()

# Example (from your table row, e.g., Condition 2 sample)
sample = {'H2': 100, 'CH4': 120, 'C2H6': 65, 'C2H4': 50, 'C2H2': 1, 'CO': 350, 'CO2': 2500}
analyzer = DGAAnalyzer(sample)
print(analyzer.suggest_analysis())

## pages 127 to 131

class DGAAnalyzer:
    def __init__(self, current_gases: dict, previous_gases: dict = None, days_between: float = None):
        self.current = {
            'H2': current_gases.get('H2', 0),
            'CH4': current_gases.get('CH4', 0),
            'C2H6': current_gases.get('C2H6', 0),
            'C2H4': current_gases.get('C2H4', 0),
            'C2H2': current_gases.get('C2H2', 0),
            'CO': current_gases.get('CO', 0),
            'CO2': current_gases.get('CO2', 0),
        }
        self.tdcg_current = sum([self.current[g] for g in ['H2', 'CH4', 'C2H6', 'C2H4', 'C2H2']])

        self.rate = {}
        self.tdcg_rate = 0
        if previous_gases and days_between and days_between > 0:
            prev_tdgc = sum([previous_gases.get(g, 0) for g in ['H2', 'CH4', 'C2H6', 'C2H4', 'C2H2']])
            self.tdcg_rate = (self.tdcg_current - prev_tdgc) / days_between
            for g in self.current:
                self.rate[g] = (self.current[g] - previous_gases.get(g, 0)) / days_between

    def ieee_condition_and_rate_action(self):
        # Approximate Condition from absolute TDCG (from earlier pages)
        if self.tdcg_current <= 720:
            cond = 1
            base = "Condition 1: Normal"
        elif self.tdcg_current <= 1920:
            cond = 2
            base = "Condition 2: Greater than normal"
        elif self.tdcg_current <= 4630:
            cond = 3
            base = "Condition 3: High decomposition"
        else:
            cond = 4
            base = "Condition 4: Severe - High risk"

        # Rate-based adjustment (IEEE Table 5 / book Table 9)
        rate_desc = ""
        sampling = ""
        action = ""
        if self.tdcg_rate < 10:
            rate_desc = "Low rate (<10 ppm/day)"
            if cond == 1: sampling, action = "Annually (6mo EHV)", "Normal operation"
            elif cond == 2: sampling, action = "Quarterly", "Exercise caution, investigate cause"
            elif cond == 3: sampling, action = "Monthly", "Extreme caution, frequent checks"
            else: sampling, action = "Weekly/Daily", "Consider removal from service"
        elif 10 <= self.tdcg_rate <= 30:
            rate_desc = "Moderate rate (10-30 ppm/day)"
            sampling = "Monthly/Weekly" if cond >= 2 else "Quarterly/Monthly"
            action = "Increased sampling; investigate load/cause"
        else:
            rate_desc = "High rate (>30 ppm/day)"
            sampling = "Weekly/Daily"
            action = "Urgent: Extreme caution, plan outage, consult experts"

        # Acetylene special flag
        acet_warning = ""
        if self.rate.get('C2H2', 0) > 1 or (self.current['C2H2'] > 10 and self.rate.get('C2H2', 0) > 0.5):
            acet_warning = "WARNING: Rising acetylene detected → possible arcing/high-energy fault!"

        return {
            'condition': cond,
            'tdcg': self.tdcg_current,
            'tdcg_rate_ppm_day': round(self.tdcg_rate, 2),
            'rate_description': rate_desc,
            'recommended_sampling': sampling,
            'recommended_action': action,
            'acetylene_alert': acet_warning
        }

    def suggest_analysis(self):
        info = self.ieee_condition_and_rate_action()
        result = f"""
DGA Rate & Action Analysis (IEEE C57.104 style + Table 9):
- TDCG: {info['tdcg']} ppm
- Condition: {info['condition']} ({'Normal' if info['condition']==1 else 'Elevated' if info['condition']==2 else 'High' if info['condition']==3 else 'Severe'})
- TDCG Rate: {info['tdcg_rate_ppm_day']} ppm/day → {info['rate_description']}
- Recommended: {info['recommended_sampling']} sampling → {info['recommended_action']}
{info['acetylene_alert']}

Current Gases: {self.current}
Rates (ppm/day): { {k: round(v,2) for k,v in self.rate.items()} }

Always: Compare trends, use ratios (Rogers/Duval) for fault type, consider headspace if available.
"""
        return result.strip()

# Example: Rising gases over 15 days
current = {'H2': 800, 'CH4': 500, 'C2H6': 120, 'C2H4': 180, 'C2H2': 60, 'CO': 1000, 'CO2': 8000}
previous = {'H2': 300, 'CH4': 200, 'C2H6': 50, 'C2H4': 80, 'C2H2': 5, 'CO': 600, 'CO2': 5000}
analyzer = DGAAnalyzer(current, previous, days_between=15)
print(analyzer.suggest_analysis())

## pages 132 to 136

class DGAAnalyzer:
    # ... (keep previous init, ieee_condition, rate, etc.)

    OSTWALD_B = {  # Approx from text/table at 25°C
        'H2': 0.0429, 'O2': 0.138, 'CO2': 0.900, 'C2H2': 0.938,
        'C2H4': 1.345, 'N2': 0.0745, 'CO': 0.102, 'C2H6': 1.99,
        'CH4': 0.337  # Note: text has 0.880 for some condition, but using table
    }

    def table_11_ratios(self):
        """Headspace-style ratios from Table 11"""
        ratios = {}
        if self.gases['H2'] > 0:
            ratios['CH4_H2'] = self.gases['CH4'] / self.gases['H2']
        if self.gases['C2H4'] > 0:
            ratios['C2H2_C2H4'] = self.gases['C2H2'] / self.gases['C2H4']
        if self.gases['C2H2'] > 0:
            ratios['C2H6_C2H2'] = self.gases['C2H6'] / self.gases['C2H2']
        if self.gases['CH4'] > 0:
            ratios['C2H2_CH4'] = self.gases['C2H2'] / self.gases['CH4']

        fault = "Unknown"
        if ratios.get('CH4_H2', 0) > 0.1 and ratios.get('C2H2_C2H4', 0) < 0.1 and \
           ratios.get('C2H6_C2H2', 0) > 0.2 and ratios.get('C2H2_CH4', 0) < 0.1:
            fault = "Thermal fault"
        elif ratios.get('C2H2_C2H4', 0) > 1 and ratios.get('C2H6_C2H2', 0) < 0.2 and \
             ratios.get('C2H2_CH4', 0) > 0.1:
            fault = "Electrical discharge / arcing"
        elif ratios.get('CH4_H2', 0) < 0.01 and ratios.get('C2H6_C2H2', 0) > 0.2:
            fault = "Corona / Partial Discharge"

        return ratios, fault

    def approximate_tcge(self):
        """Simplified TCG_e % (equivalent combustible gas in headspace)"""
        numerator = 0
        denom_sum = 0
        for gas, conc in self.gases.items():
            if gas in self.OSTWALD_B and conc > 0:
                b = self.OSTWALD_B[gas]
                numerator += conc / b  # rough contrib
                denom_sum += 1 / b
        if denom_sum > 0:
            tcge = (numerator / denom_sum) / 10000  # rough scaling to %
            return round(tcge, 2)
        return 0

    def suggest_analysis(self):
        # ... previous
        ratios11, fault11 = self.table_11_ratios()
        tcge = self.approximate_tcge()

        extra = f"""
Headspace-Style Ratios (Table 11): {ratios11}
Suggested Fault (from ratios): {fault11}

Approximate TCG_e (% equivalent combustible gas): {tcge}% 
(If >2-5%: Investigate headspace/relay; high values indicate active fault)
"""
        return (previous_result + extra).strip()  # combine with prior

# Example usage remains similar; add historical for rates.

## 137 to 141

class DGAAnalyzer:
    # ... keep previous code (gases dict, TDCG, rates, ratios, etc.)

    def key_gas_method(self):
        combustibles = {
            'H2': self.gases['H2'],
            'CH4': self.gases['CH4'],
            'C2H6': self.gases['C2H6'],
            'C2H4': self.gases['C2H4'],
            'C2H2': self.gases['C2H2'],
        }
        total_comb = sum(combustibles.values())
        if total_comb == 0:
            return {}, "No combustible gases → normal or very early stage"

        percentages = {k: round((v / total_comb) * 100, 1) for k, v in combustibles.items() if v > 0}

        dominant = max(percentages, key=percentages.get) if percentages else None
        fault = "Unknown / Mixed"

        if dominant == 'H2' and percentages.get('H2', 0) > 70:
            fault = "Partial Discharge / Corona (PD) - High H₂ dominant"
        elif dominant == 'C2H2' and percentages.get('C2H2', 0) > 20:
            fault = "Arcing / High-Energy Discharge - High C₂H₂"
        elif dominant == 'C2H4' and percentages.get('C2H4', 0) > 50:
            fault = "Thermal fault in oil (>300–700°C) - High C₂H₄"
        elif self.gases['CO'] > self.gases['H2'] * 5 and self.gases['CO'] > 300:  # CO dominant if high
            fault = "Cellulose / Paper Overheating (80–300°C) - High CO"
        elif dominant == 'CH4' and percentages.get('CH4', 0) > 40:
            fault = "Low-temperature thermal fault (<300°C)"

        return percentages, fault

    def suggest_analysis(self):
        # ... previous results
        perc, key_fault = self.key_gas_method()

        extra = f"""
Key Gas Method (Relative % Combustibles):
- Percentages: {perc}
- Suggested Fault: {key_fault}

Combine with ratios (e.g., Table 11), Duval triangle points, trending, and IEEE condition for best diagnosis.
High C₂H₂ or rapid CO rise → urgent action!
"""
        return (previous_result + extra).strip()  # append to prior output

# Example: PD-like sample
sample_pd = {'H2': 500, 'CH4': 80, 'C2H6': 5, 'C2H4': 5, 'C2H2': 2, 'CO': 100, 'CO2': 2000}
analyzer = DGAAnalyzer(sample_pd)
print(analyzer.suggest_analysis())

## 142 to 146

class DGAAnalyzer:
    # ... previous init, gases, TDCG, rates, key_gas, etc.

    IEC_L1 = {'H2': 100, 'CH4': 75, 'C2H2': 3, 'C2H4': 75, 'C2H6': 75, 'CO': 700, 'CO2': 7000}
    IEC_G1_MONTH = {'H2': 10, 'CH4': 8, 'C2H2': 3, 'C2H4': 8, 'C2H6': 8, 'CO': 70, 'CO2': 700}
    IEC_G2_MONTH = {'H2': 50, 'CH4': 38, 'C2H2': 3, 'C2H4': 38, 'C2H6': 38, 'CO': 350, 'CO2': 3500}

    def iec_rate_flags(self, monthly_rates: dict = None):
        """Check against IEC G1/G2 monthly rates. Provide dict of monthly rates (or compute from daily * 30)"""
        if monthly_rates is None:
            # Assume self.rate is daily; approximate monthly
            monthly_rates = {k: v * 30 for k, v in self.rate.items() if v is not None}

        flags = {}
        for gas, rate in monthly_rates.items():
            if gas in self.IEC_G1_MONTH:
                if rate > self.IEC_G2_MONTH[gas]:
                    flags[gas] = f"{rate:.1f} ppm/month → > G2 (significant; urgent)"
                elif rate > self.IEC_G1_MONTH[gas]:
                    flags[gas] = f"{rate:.1f} ppm/month → > G1 (monitor closely)"
                else:
                    flags[gas] = f"{rate:.1f} ppm/month → normal"

        return flags

    def approximate_fault_temp_profile(self):
        """Rough match to temperature diagram based on dominant gases/ratios"""
        perc, _ = self.key_gas_method()
        ratios, _ = self.rogers_like_ratios()

        if perc.get('H2', 0) > 70:
            return "Partial Discharge (low energy, <150°C equivalent)"
        if perc.get('C2H2', 0) > 20:
            return "Arcing / high-energy discharge (>700–1000°C)"
        if perc.get('C2H4', 0) > 50 or ratios.get('C2H4_C2H6', 0) > 1:
            return "High-temperature thermal in oil (500–800°C+)"
        if perc.get('CH4', 0) > 40 or ratios.get('CH4_H2', 0) > 1:
            return "Low/medium thermal fault (150–500°C)"
        if self.gases['CO'] > 500 and self.gases['CO'] > self.gases.get('H2', 0) * 5:
            return "Cellulose/paper overheating (80–300°C)"
        return "No clear profile; check ratios/trends"

    def suggest_analysis(self):
        # ... previous
        rate_flags = self.iec_rate_flags()  # pass monthly if available
        temp_profile = self.approximate_fault_temp_profile()

        extra = f"""
IEC Rate Flags (monthly approx.): {rate_flags}
Approximate Fault Temperature Profile (from diagram): {temp_profile}

If exceeding G2 or high C₂H₂: Immediate investigation (outage possible).
Always trend + use Duval/ratios for precise type.
"""
        return (previous_result + extra).strip()

## 147 to 151

class DGAAnalyzer:
    # ... keep all previous (gases, TDCG, key_gas, rates, etc.)

    IEC_L1 = {'H2': 100, 'CH4': 75, 'C2H2': 3, 'C2H4': 75, 'C2H6': 75, 'CO': 700, 'CO2': 7000}
    IEC_G1_MONTH = {'H2': 10, 'CH4': 8, 'C2H2': 3, 'C2H4': 8, 'C2H6': 8, 'CO': 70, 'CO2': 700}
    IEC_G2_MONTH = {'H2': 50, 'CH4': 38, 'C2H2': 3, 'C2H4': 38, 'C2H6': 38, 'CO': 350, 'CO2': 3500}

    SATURATION_25C = {  # Rough ppm at 1 atm / 25°C from table
        'H2': 70000, 'N2': 86000, 'O2': 160000, 'CO': 30000,
        'CO2': 120000, 'CH4': 300000, 'C2H6': 280000,
        'C2H4': 280000, 'C2H2': 400000
    }

    def dornenburg_ratios(self):
        ratios = {}
        if self.gases['H2'] > 0: ratios['R1'] = self.gases['CH4'] / self.gases['H2']
        if self.gases['C2H4'] > 0: ratios['R2'] = self.gases['C2H2'] / self.gases['C2H4']
        if self.gases['CH4'] > 0: ratios['R3'] = self.gases['C2H2'] / self.gases['CH4']
        if self.gases['C2H2'] > 0: ratios['R4'] = self.gases['C2H6'] / self.gases['C2H2']
        if self.gases['C2H6'] > 0: ratios['R5'] = self.gases['C2H4'] / self.gases['C2H6']

        fault = "Unknown"
        # Simplified: Thermal if R1 >1, low R2/R3; Electrical if high R2/R3
        if ratios.get('R1', 0) > 1 and ratios.get('R2', 0) < 1:
            fault = "Possible thermal fault"
        if ratios.get('R2', 0) > 1 or ratios.get('R3', 0) > 1:
            fault = "Possible electrical discharge / arcing"
        # Add more logic as per full method (needs min levels)

        return ratios, fault

    def solubility_warning(self):
        warnings = []
        for gas, conc in self.gases.items():
            if gas in self.SATURATION_25C and conc > 0.5 * self.SATURATION_25C[gas]:
                warnings.append(f"{gas}: High concentration ({conc} ppm) → approaching saturation; possible high partial pressure or fault")
        return warnings or ["No major saturation flags"]

    def suggest_analysis(self):
        # ... previous outputs
        dorn_ratios, dorn_fault = self.dornenburg_ratios()
        sol_warn = self.solubility_warning()

        extra = f"""
Dornenburg Ratios (R1-R5): {dorn_ratios}
Suggested from Dornenburg: {dorn_fault}

Solubility Saturation Warnings (25°C approx.): {sol_warn}

IEC Monthly Rate Flags (if rates provided): Use iec_rate_flags() with monthly dict.
High acetylene or rates > G2 → urgent action required.
"""
        return (previous_result + extra).strip()

# Example call remains as before.

## 152 to 156

class DGAAnalyzer:
    # ... previous code

    DORN_L1_MIN = {'H2': 100, 'CH4': 120, 'CO': 350, 'C2H2': 35, 'C2H4': 50, 'C2H6': 65}

    def dornenburg_check(self):
        # Check if eligible (gases > L1)
        eligible = all(self.gases.get(g, 0) >= thresh for g, thresh in self.DORN_L1_MIN.items() if g in self.gases)
        if not eligible:
            return "Not eligible: Key gases below L1 thresholds for Dornenburg"

        ratios = {}
        if self.gases['H2'] > 0: ratios['R1'] = self.gases['CH4'] / self.gases['H2']
        if self.gases['C2H4'] > 0: ratios['R2'] = self.gases['C2H2'] / self.gases['C2H4']
        if self.gases['CH4'] > 0: ratios['R3'] = self.gases['C2H2'] / self.gases['CH4']
        if self.gases['C2H2'] > 0: ratios['R4'] = self.gases['C2H6'] / self.gases['C2H2']

        # Simplified fault mapping from typical Dornenburg (book-like ranges)
        fault = "No clear match"
        if ratios.get('R1', 0) > 1 and ratios.get('R2', 0) < 1 and ratios.get('R3', 0) < 0.3 and ratios.get('R4', 0) > 1:
            fault = "Thermal fault (overheating)"
        elif ratios.get('R2', 0) > 1 or ratios.get('R3', 0) > 0.1:
            fault = "Electrical discharge / arcing"
        elif ratios.get('R1', 0) > 0.75 and ratios.get('R4', 0) > 0.2:
            fault = "Possible low/medium thermal or mixed"

        return {
            'eligible': eligible,
            'ratios': ratios,
            'suggested_fault': fault,
            'note': "Confirm with multiple ratios and trends; use if gases significantly exceed L1"
        }

    def suggest_analysis(self):
        # ... previous
        dorn = self.dornenburg_check()

        extra = f"""
Dornenburg Ratio Check:
- Eligible for method: {'Yes' if dorn['eligible'] else 'No (gases below L1 mins)'}
- Ratios: {dorn['ratios']}
- Suggested Fault: {dorn['suggested_fault']}
- Note: {dorn['note']}

Use with Rogers/IEC ratios, key gas %, temperature profile, and trending for best accuracy.
"""
        return (previous_result + extra).strip()

## 157 to 161

class DGAAnalyzer:
    # ... previous methods

    def iec60599_ratios(self):
        ratios = {}
        if self.gases['H2'] > 0:
            ratios['CH4_H2'] = self.gases['CH4'] / self.gases['H2']
        if self.gases['C2H4'] > 0:
            ratios['C2H2_C2H4'] = self.gases['C2H2'] / self.gases['C2H4']
        if self.gases['C2H6'] > 0:
            ratios['C2H4_C2H6'] = self.gases['C2H4'] / self.gases['C2H6']

        # IEC-like codes (0,1,2) from book ranges
        codes = {}
        codes['R1_CH4_H2'] = 5 if ratios.get('CH4_H2', 0) < 0.1 else \
                             0 if 0.1 <= ratios.get('CH4_H2', 0) <= 1 else \
                             1 if 1 < ratios.get('CH4_H2', 0) <= 3 else 2

        codes['R2_C2H2_C2H4'] = 0 if ratios.get('C2H2_C2H4', 0) < 0.1 else \
                                1 if 0.1 <= ratios.get('C2H2_C2H4', 0) <= 3 else 2

        codes['R3_C2H4_C2H6'] = 0 if ratios.get('C2H4_C2H6', 0) < 1 else \
                                1 if 1 <= ratios.get('C2H4_C2H6', 0) <= 3 else 2

        # Fault mapping (simplified from IEC codes and book Table 19)
        fault = "No diagnosis (check thresholds)"
        if codes['R1_CH4_H2'] == 5 and codes['R2_C2H2_C2H4'] == 0 and codes['R3_C2H4_C2H6'] < 1:
            fault = "PD - Partial Discharge"
        elif codes['R2_C2H2_C2H4'] > 1 and codes['R3_C2H4_C2H6'] > 1:
            fault = "D1 - Low energy discharge" if codes['R2_C2H2_C2H4'] > 1 else "D2 - High energy discharge / arcing"
        elif codes['R1_CH4_H2'] > 1 and codes['R3_C2H4_C2H6'] < 1:
            fault = "T1 - Thermal <300°C"
        elif codes['R1_CH4_H2'] > 1 and 1 <= codes['R3_C2H4_C2H6'] <= 4:
            fault = "T2 - Thermal 300–700°C"
        elif codes['R1_CH4_H2'] > 1 and codes['R3_C2H4_C2H6'] > 4:
            fault = "T3 - Thermal >700°C"

        return {
            'ratios': ratios,
            'codes': codes,
            'fault': fault,
            'note': "Requires gases above typical thresholds; combine with trends and other methods"
        }

    def suggest_analysis(self):
        # ... previous
        iec = self.iec60599_ratios()

        extra = f"""
IEC 60599 Ratio Method:
- Ratios: {iec['ratios']}
- Codes (0/1/2): {iec['codes']}
- Suggested Fault: {iec['fault']}
- Note: {iec['note']}

This matches IEC 60599 standard (with book-specific ranges). Use Duval for confirmation if hydrocarbons high.
"""
        return (previous_result + extra).strip()

## 162 to 166

class DGAAnalyzer:
    # ... all previous methods

    H2_PERCENTILES = {
        55: 70,    # 55% of units < 70 ppm
        85: 100,
        95: 110,   # approximate from text
        98: 150    # rough upper tail
    }

    def h2_percentile_status(self):
        h2 = self.gases.get('H2', 0)
        status = "Normal"
        level = "Below 55%"
        for pct, thresh in sorted(self.H2_PERCENTILES.items(), reverse=True):
            if h2 >= thresh:
                level = f"Above {pct}% norm"
                if pct >= 95:
                    status = "Abnormal – Investigate"
                elif pct >= 85:
                    status = "Elevated – Monitor closely"
                break
        return {
            'H2_ppm': h2,
            'percentile_level': level,
            'status': status,
            'action': "Urgent if rising fast or >110–150 ppm"
        }

    def final_recommendation(self):
        iec = self.iec60599_ratios()
        key = self.key_gas_method()
        rate = self.tdcg_rate if hasattr(self, 'tdcg_rate') else 0
        h2_stat = self.h2_percentile_status()

        action = "Continue routine monitoring"
        if h2_stat['status'] in ["Elevated – Monitor closely", "Abnormal – Investigate"]:
            action = "Increase sampling frequency + trend analysis"
        if rate > 30 or self.gases.get('C2H2', 0) > 10 or iec['fault'] in ["D1", "D2", "T3"]:
            action = "URGENT: Detailed investigation, possible outage"
        elif iec['fault'] in ["PD", "T1", "T2"]:
            action = "Moderate attention: Frequent DGA + electrical tests"

        return f"""
Final Book-Style Recommendation:
- H₂ Status: {h2_stat['percentile_level']} → {h2_stat['status']}
- IEC Fault: {iec['fault']}
- Key Gas Suggestion: {key[1]}
- Recommended Action: {action}

Always: Compare with previous samples. If rapid rise or acetylene present → act immediately.
"""

## 167 to 171

class DGAAnalyzer:
    # ... keep all previous methods

    OLTC_HIGH_C2H2 = {'typical': (60, 280), '90pct_annual_increase': (21, 37)}
    NON_OLTC_MAX_C2H2 = {'typical': 20, '90pct_annual': 4}

    def oltc_specific_check(self, has_oltc: bool = True):
        c2h2 = self.gases.get('C2H2', 0)
        status = "Normal for type"
        alert = ""

        if has_oltc:
            if c2h2 < self.OLTC_HIGH_C2H2['typical'][0]:
                status = "Lower than typical for OLTC – possible under-gassing or normal low activity"
            elif c2h2 > self.OLTC_HIGH_C2H2['typical'][1]:
                alert = "WARNING: C₂H₂ higher than typical OLTC range – possible diverter switch fault"
        else:
            if c2h2 > self.NON_OLTC_MAX_C2H2['typical']:
                alert = "CRITICAL: Acetylene detected in non-OLTC transformer – possible serious fault (arcing)"

        return {
            'has_oltc': has_oltc,
            'C2H2_ppm': c2h2,
            'status': status,
            'alert': alert,
            'recommendation': "If rising or > upper limit → inspect OLTC diverter/selector"
        }

    def percentile_norm_check(self):
        h2 = self.gases.get('H2', 0)
        if h2 <= 70:
            level = "55th percentile or below – very normal"
        elif h2 <= 100:
            level = "55–85th percentile – normal range"
        elif h2 <= 110:
            level = "85–95th percentile – monitor"
        else:
            level = ">95th percentile – abnormal, investigate"

        return {
            'H2': h2,
            'percentile_level': level,
            'action': "Increase frequency if >100 ppm or rising"
        }

    def suggest_analysis(self):
        # ... previous outputs
        oltc_check = self.oltc_specific_check(has_oltc=True)  # change to False if known
        perc_check = self.percentile_norm_check()

        extra = f"""
OLTC-Specific Check (assuming OLTC present):
- C₂H₂: {oltc_check['C2H2_ppm']} ppm → {oltc_check['status']}
- Alert: {oltc_check['alert']}

Percentile Norms (H₂):
- {perc_check['percentile_level']}
- Action: {perc_check['action']}

If OLTC-equipped: Higher acetylene expected – focus on C₂H₂ trend and IEC ratios.
"""
        return (previous_result + extra).strip()

## 172 to 176

class DGAAnalyzer:
    # ... keep all previous methods

    def duval_triangle_1(self):
        """Duval Triangle 1: only CH4, C2H4, C2H2 (normalized to 100%)"""
        total = self.gases.get('CH4', 0) + self.gases.get('C2H4', 0) + self.gases.get('C2H2', 0)
        if total <= 0:
            return "No hydrocarbons → no Duval diagnosis possible"

        pct = {
            'CH4': 100 * self.gases['CH4'] / total,
            'C2H4': 100 * self.gases['C2H4'] / total,
            'C2H2': 100 * self.gases['C2H2'] / total
        }

        # Duval 1 zones (approximate barycentric regions)
        if pct['C2H2'] > 13 and pct['C2H4'] < 23 and pct['CH4'] > 40:
            fault = "PD - Partial Discharge"
        elif pct['C2H2'] > 13 and pct['C2H4'] > 23:
            fault = "D1 - Low energy discharge"
        elif pct['C2H2'] > 13 and pct['C2H4'] < 23 and pct['CH4'] < 40:
            fault = "D2 - High energy discharge / arcing"
        elif pct['C2H2'] < 13 and pct['C2H4'] < 40 and pct['CH4'] > 60:
            fault = "T1 - Thermal fault <300°C"
        elif pct['C2H2'] < 13 and 40 <= pct['C2H4'] < 50:
            fault = "T2 - Thermal fault 300–700°C"
        elif pct['C2H2'] < 13 and pct['C2H4'] > 50:
            fault = "T3 - Thermal fault >700°C"
        else:
            fault = "DT - Mixed thermal + discharge or uncertain"

        return {
            'percentages': pct,
            'fault': fault,
            'note': "Only valid if total CH₄+C₂H₄+C₂H₂ > ~10–50 ppm; combine with other methods"
        }

    def suggest_analysis(self):
        # ... previous outputs
        duval = self.duval_triangle_1()

        extra = f"""
Duval Triangle 1 (Hydrocarbon %):
- % CH₄: {duval['percentages']['CH4']:.1f}%
- % C₂H₄: {duval['percentages']['C2H4']:.1f}%
- % C₂H₂: {duval['percentages']['C2H2']:.1f}%
- Suggested Fault: {duval['fault']}
- Note: {duval['note']}

This is the classic IEC Duval Triangle — very reliable for thermal & discharge faults when hydrocarbons are present.
"""
        return (previous_result + extra).strip()

## 177 to 181

class DGAAnalyzer:
    # ... all previous

    def estimate_dp_from_furan(self, furfural_ppb: float = None):
        """Very approximate DP from 2-Furaldehyde (2-FAL) in ppb"""
        if furfural_ppb is None:
            return "No furan data provided"

        if furfural_ppb < 100:
            dp = 800 - (furfural_ppb / 0.5)  # rough
            life = ">80 years"
        elif furfural_ppb < 500:
            dp = 700 - (furfural_ppb / 2)
            life = "50–80 years"
        elif furfural_ppb < 2000:
            dp = 500 - (furfural_ppb / 5)
            life = "30–50 years"
        else:
            dp = 300 - (furfural_ppb / 10)
            life = "<30 years (high risk)"

        dp = max(150, min(1300, dp))  # clamp realistic range

        return {
            '2FAL_ppb': furfural_ppb,
            'estimated_DP': round(dp),
            'remaining_life_estimate': life,
            'warning': "If DP < 300 → high mechanical risk even if DGA normal"
        }

    def final_book_recommendation(self, furfural_ppb=None, has_oltc=True):
        oltc = self.oltc_specific_check(has_oltc)
        duval = self.duval_triangle_1()
        dp_est = self.estimate_dp_from_furan(furfural_ppb)

        return f"""
Book Final Summary Recommendation:
- OLTC Status: {oltc['status']} (C₂H₂ = {oltc['C2H2_ppm']} ppm) – {oltc['alert']}
- Duval Triangle Fault: {duval['fault']}
- Paper Aging (if 2-FAL known): DP ≈ {dp_est['estimated_DP']} → {dp_est['remaining_life_estimate']}
  {dp_est['warning']}

Overall:
- If active fault (D1/D2/T3 or rising C₂H₂) → urgent inspection
- If normal DGA but high 2-FAL/low DP → plan long-term replacement
- Always: Trend DGA + furan + electrical tests + visual inspection
"""

## 182 to 190