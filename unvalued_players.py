from pybaseball import batting_stats as bs
from pybaseball import pitching_stats as ps
import pandas as pd
import numpy as np  # We need numpy for efficient calculations

def calculate_player_value(stats_df, salary_df):
    """
    Merges player stats with salaries, calculates value metrics, 
    and returns a sorted DataFrame.
    """
    # 1. Merge stats with salary data
    # We use .copy() to avoid a common pandas warning (SettingWithCopyWarning)
    joined = stats_df.merge(salary_df[['Name', 'Salary']], on='Name', how='left').copy()

    # 2. Define conditions for calculations
    # This is much faster than checking row-by-row
    valid_salary = (joined["Salary"].notnull()) & (joined["Salary"] > 0)
    valid_war = (joined["WAR"] != 0)

    # 3. Calculate WAR per Million (Vectorized)
    # np.where(condition, value_if_true, value_if_false)
    calc_war_per_mil = joined["WAR"] / (joined["Salary"] / 1_000_000)
    joined["WAR_per_Million"] = np.where(
        valid_salary,    # If salary is valid...
        calc_war_per_mil, # ...do the calculation...
        None              # ...otherwise, set to None.
    )

    # 4. Calculate Dollars per WAR (Vectorized)
    calc_dollars_per_war = joined["Salary"] / joined["WAR"]
    joined["Dollars_per_WAR"] = np.where(
        valid_salary & valid_war, # If salary AND WAR are valid...
        calc_dollars_per_war,     # ...do the calculation...
        None                      # ...otherwise, set to None.
    )
    
    # 5. Format columns for printing (after all calculations are done)
    joined['Dollars_per_WAR'] = joined['Dollars_per_WAR'].apply(
        lambda x: f"${x:,.0f}" if pd.notnull(x) else "N/A"
    )
    joined['Salary'] = joined['Salary'].apply(
        lambda x: f"${x:,.0f}" if pd.notnull(x) else "N/A"
    )

    # 6. Sort by the value metric
    sorted_df = joined.sort_values(by="WAR_per_Million", ascending=False, na_position='last')
    
    return sorted_df

# --- Main Script Logic ---

# 1. Load and prepare all data
batting_df = bs(2025)
pitching_df = ps(2025)
salary_df = pd.read_csv('mlb_salaries_2025.csv')
salary_df = salary_df.rename(columns={'Player': 'Name'})

# 2. Filter data (using .copy() to prevent warnings)
qualified_batters = batting_df[batting_df["PA"] > 250].copy()
qualified_pitchers = pitching_df[pitching_df["IP"] > 161].copy()

# 3. Process both DataFrames using our new function
sorted_batters = calculate_player_value(qualified_batters, salary_df)
sorted_pitchers = calculate_player_value(qualified_pitchers, salary_df)

# 4. Print the results
cols_to_print = ['Name', 'Team', 'WAR', 'Salary', 'WAR_per_Million', 'Dollars_per_WAR']

print("--- 🥇 Top 25 Most Undervalued Batters (2025) ---")
print(sorted_batters[cols_to_print].head(25).to_string()) # .to_string() ensures it prints well
print("\n") # Add a space between tables

print("--- 🥇 Top 25 Most Undervalued Pitchers (2025) ---")
print(sorted_pitchers[cols_to_print].head(25).to_string())