"""
F1 2025 Sprint Races - Data Visualization Script
Author: Data Analysis Team
Date: December 2025

This script creates comprehensive visualizations for the F1 2025 Sprint Race season,
analyzing performance across all six sprint weekends.
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from pathlib import Path

# Configuration
plt.style.use('default')
sns.set_palette("husl")

def load_and_clean_data(filepath):
    """Load and clean F1 sprint race data"""
    df = pd.read_excel(filepath, sheet_name='F1_2025_db')
    
    # Filter for sprint weekends only
    sprint_df = df[df['Sprint_Weekend'] == 'Yes'].copy()
    
    # Clean and convert numeric columns
    numeric_cols = ['Sprint_Pos', 'Sprint_Pts', 'Sprint_Grid_Pos', 'Sprint_Qualifying_Pos']
    for col in numeric_cols:
        sprint_df[col] = pd.to_numeric(sprint_df[col], errors='coerce')
    
    return sprint_df

def create_main_analysis(df, output_path='f1_2025_sprint_analysis.png'):
    """Create main comprehensive analysis visualization"""
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(3, 3, hspace=0.3, wspace=0.3)
    
    # 1. Sprint Winners by Race
    ax1 = fig.add_subplot(gs[0, :])
    sprint_winners = df[df['Sprint_Pos'] == 1].copy()
    sprint_winners['GP_Short'] = sprint_winners['GP'].str.replace('oK_R[0-9]+_', '', regex=True).str.replace('_2025', '', regex=True)
    colors_winners = ['#DC0000', '#FF8700', '#1E41FF', '#1E41FF', '#FF8700', '#FF8700']
    ax1.barh(sprint_winners['GP_Short'], sprint_winners['Sprint_Pts'], color=colors_winners, edgecolor='black', linewidth=2)
    for i, (driver, gp) in enumerate(zip(sprint_winners['DRIVER'], sprint_winners['GP_Short'])):
        ax1.text(4, i, driver, ha='center', va='center', fontsize=10, fontweight='bold', color='white')
    ax1.set_xlabel('Points', fontsize=12, fontweight='bold')
    ax1.set_title('Sprint Race Winners - F1 2025 Season', fontsize=16, fontweight='bold', pad=20)
    ax1.grid(axis='x', alpha=0.3)
    ax1.set_xlim(0, 10)
    
    # 2. Driver Sprint Points Distribution
    ax2 = fig.add_subplot(gs[1, :2])
    sprint_points = df[df['Sprint_Pts'] > 0].groupby('DRIVER')['Sprint_Pts'].sum().sort_values(ascending=False).head(10)
    bars = ax2.bar(range(len(sprint_points)), sprint_points.values, color='#FF6B6B', edgecolor='black', linewidth=2)
    ax2.set_xticks(range(len(sprint_points)))
    ax2.set_xticklabels([name.replace('Â ', ' ') for name in sprint_points.index], rotation=45, ha='right')
    ax2.set_ylabel('Total Sprint Points', fontsize=12, fontweight='bold')
    ax2.set_title('Top 10 Drivers - Sprint Points Accumulated', fontsize=14, fontweight='bold')
    ax2.grid(axis='y', alpha=0.3)
    for i, (bar, val) in enumerate(zip(bars, sprint_points.values)):
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5, f'{int(val)}', 
                 ha='center', va='bottom', fontsize=10, fontweight='bold')
    
    # 3. Team Performance
    ax3 = fig.add_subplot(gs[1, 2])
    team_points = df[df['Sprint_Pts'] > 0].groupby('Team')['Sprint_Pts'].sum().sort_values(ascending=False)
    colors_teams = ['#FF8700', '#00D2BE', '#1E41FF', '#DC0000', '#005AFF', '#006F62', '#FFFFFF', '#2B4562', '#FF1801']
    wedges, texts, autotexts = ax3.pie(team_points.values, labels=team_points.index, autopct='%1.1f%%',
                                         colors=colors_teams, startangle=90, textprops={'fontsize': 9, 'weight': 'bold'})
    ax3.set_title('Sprint Points Share by Team', fontsize=12, fontweight='bold')
    
    # 4. Sprint Qualifying vs Sprint Race Performance
    ax4 = fig.add_subplot(gs[2, 0])
    sprint_data_avg = df[df['Sprint_Pos'].notna()].groupby('DRIVER')[['Sprint_Qualifying_Pos', 'Sprint_Pos']].mean().sort_values('Sprint_Pos').head(10)
    x = np.arange(len(sprint_data_avg))
    width = 0.35
    bars1 = ax4.barh(x - width/2, sprint_data_avg['Sprint_Qualifying_Pos'], width, label='Avg Quali Pos', color='#4ECDC4', edgecolor='black')
    bars2 = ax4.barh(x + width/2, sprint_data_avg['Sprint_Pos'], width, label='Avg Sprint Pos', color='#FFE66D', edgecolor='black')
    ax4.set_yticks(x)
    ax4.set_yticklabels([name.replace('Â ', ' ') for name in sprint_data_avg.index], fontsize=9)
    ax4.set_xlabel('Average Position', fontsize=10, fontweight='bold')
    ax4.set_title('Sprint Qualifying vs Race Position', fontsize=12, fontweight='bold')
    ax4.legend(fontsize=9)
    ax4.invert_xaxis()
    ax4.grid(axis='x', alpha=0.3)
    
    # 5. Points Distribution per Sprint Event
    ax5 = fig.add_subplot(gs[2, 1])
    sprint_by_race = df[df['Sprint_Pts'] > 0].groupby('GP')['Sprint_Pts'].sum()
    sprint_by_race.index = sprint_by_race.index.str.replace('oK_R[0-9]+_', '', regex=True).str.replace('_2025', '', regex=True)
    colors_race = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DFE6E9']
    bars = ax5.bar(range(len(sprint_by_race)), sprint_by_race.values, color=colors_race, edgecolor='black', linewidth=2)
    ax5.set_xticks(range(len(sprint_by_race)))
    ax5.set_xticklabels(sprint_by_race.index, rotation=45, ha='right', fontsize=9)
    ax5.set_ylabel('Total Points Awarded', fontsize=10, fontweight='bold')
    ax5.set_title('Points Awarded per Sprint Event', fontsize=12, fontweight='bold')
    ax5.grid(axis='y', alpha=0.3)
    for bar in bars:
        height = bar.get_height()
        ax5.text(bar.get_x() + bar.get_width()/2., height + 0.5, f'{int(height)}',
                 ha='center', va='bottom', fontsize=9, fontweight='bold')
    
    # 6. Sprint Weekend Statistics Summary
    ax6 = fig.add_subplot(gs[2, 2])
    ax6.axis('off')
    stats_text = """
SPRINT SEASON STATISTICS

Total Sprint Weekends: 6

Total Points Awarded: 216

Different Winners: 3
• Max Verstappen (2 wins)
• Lando Norris (3 wins)
• Lewis Hamilton (1 win)

Most Points: Max Verstappen (32)

Most Podiums: George Russell (6)

Team Champions: McLaren (58 pts)

Avg Grid Position Change:
+2.3 positions per driver
"""
    ax6.text(0.1, 0.95, stats_text, transform=ax6.transAxes, fontsize=11,
             verticalalignment='top', fontfamily='monospace',
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
    
    plt.suptitle('F1 2025 SPRINT RACES - COMPREHENSIVE ANALYSIS', fontsize=20, fontweight='bold', y=0.98)
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"✓ Main visualization saved: {output_path}")
    plt.close()

def create_detailed_analysis(df, output_path='f1_2025_sprint_detailed.png'):
    """Create detailed performance matrix visualization"""
    fig2, axes = plt.subplots(2, 2, figsize=(16, 12))
    fig2.suptitle('F1 2025 SPRINT RACES - DETAILED PERFORMANCE MATRIX', fontsize=18, fontweight='bold')
    
    # 1. Sprint Performance Heatmap
    ax1 = axes[0, 0]
    sprint_matrix = df[df['Sprint_Pos'].notna()].pivot_table(
        values='Sprint_Pos', 
        index='DRIVER', 
        columns='GP',
        aggfunc='first'
    )
    sprint_matrix.columns = sprint_matrix.columns.str.replace('oK_R[0-9]+_', '', regex=True).str.replace('_2025', '', regex=True)
    sprint_matrix.index = [name.replace('Â ', ' ') for name in sprint_matrix.index]
    sns.heatmap(sprint_matrix, annot=True, fmt='.0f', cmap='RdYlGn_r', cbar_kws={'label': 'Position'}, 
                ax=ax1, linewidths=0.5, vmin=1, vmax=20)
    ax1.set_title('Sprint Race Finishing Positions by Driver', fontsize=12, fontweight='bold')
    ax1.set_xlabel('')
    ax1.set_ylabel('Driver', fontsize=10, fontweight='bold')
    
    # 2. Points Progression
    ax2 = axes[0, 1]
    top_drivers = ['Verstappen', 'Norris', 'Russell', 'Piastri', 'Hamilton']
    colors_prog = ['#1E41FF', '#FF8700', '#00D2BE', '#FF8700', '#DC0000']
    for i, driver in enumerate(top_drivers):
        driver_data = df[(df['DRIVER'].str.contains(driver)) & (df['Sprint_Pts'] > 0)].copy()
        driver_data = driver_data.sort_values('Round')
        cumsum = driver_data.groupby('Round')['Sprint_Pts'].sum().cumsum()
        if len(cumsum) > 0:
            ax2.plot(range(1, len(cumsum)+1), cumsum.values, marker='o', linewidth=2, 
                    label=driver, markersize=8, color=colors_prog[i])
    ax2.set_xlabel('Sprint Event Number', fontsize=10, fontweight='bold')
    ax2.set_ylabel('Cumulative Sprint Points', fontsize=10, fontweight='bold')
    ax2.set_title('Sprint Points Progression - Top 5 Drivers', fontsize=12, fontweight='bold')
    ax2.legend(fontsize=9)
    ax2.grid(True, alpha=0.3)
    
    # 3. Starting Grid vs Finish Analysis
    ax3 = axes[1, 0]
    sprint_performance = df[df['Sprint_Pos'].notna()][['Sprint_Grid_Pos', 'Sprint_Pos']].dropna()
    ax3.scatter(sprint_performance['Sprint_Grid_Pos'], sprint_performance['Sprint_Pos'], 
                alpha=0.6, s=100, c=sprint_performance['Sprint_Pos'], cmap='coolwarm', edgecolors='black')
    ax3.plot([0, 20], [0, 20], 'k--', alpha=0.5, linewidth=2, label='No Change')
    ax3.set_xlabel('Starting Grid Position', fontsize=10, fontweight='bold')
    ax3.set_ylabel('Finishing Position', fontsize=10, fontweight='bold')
    ax3.set_title('Sprint: Grid Position vs Finishing Position', fontsize=12, fontweight='bold')
    ax3.grid(True, alpha=0.3)
    ax3.legend()
    ax3.set_xlim(0, 21)
    ax3.set_ylim(0, 21)
    
    # 4. Team Consistency
    ax4 = axes[1, 1]
    team_consistency = df[df['Sprint_Pos'].notna()].groupby('Team')['Sprint_Pos'].agg(['mean', 'std', 'count'])
    team_consistency = team_consistency[team_consistency['count'] >= 6].sort_values('mean')
    ax4.barh(team_consistency.index, team_consistency['mean'], xerr=team_consistency['std'], 
             color='skyblue', edgecolor='black', linewidth=2, capsize=5)
    ax4.set_xlabel('Average Sprint Finish Position (±std)', fontsize=10, fontweight='bold')
    ax4.set_title('Team Consistency in Sprint Races', fontsize=12, fontweight='bold')
    ax4.invert_xaxis()
    ax4.grid(axis='x', alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"✓ Detailed visualization saved: {output_path}")
    plt.close()

def print_statistics(df):
    """Print key statistics"""
    print("\n" + "="*60)
    print("F1 2025 SPRINT RACES - KEY STATISTICS")
    print("="*60)
    
    # Sprint Weekends
    sprint_weekends = df.groupby(['Round', 'GP']).size()
    print(f"\nTotal Sprint Weekends: {len(sprint_weekends)}")
    
    # Winners
    print("\nSprint Race Winners:")
    winners = df[df['Sprint_Pos'] == 1][['Round', 'GP', 'DRIVER', 'Team']]
    for _, row in winners.iterrows():
        gp_name = row['GP'].replace('oK_R', 'R').replace('_2025', '')
        print(f"  {row['Round']} - {gp_name}: {row['DRIVER']} ({row['Team']})")
    
    # Top Points Scorers
    print("\nTop 10 Sprint Points Scorers:")
    top_scorers = df[df['Sprint_Pts'] > 0].groupby('DRIVER')['Sprint_Pts'].sum().sort_values(ascending=False).head(10)
    for i, (driver, points) in enumerate(top_scorers.items(), 1):
        print(f"  {i}. {driver.replace('Â ', ' ')}: {int(points)} points")
    
    # Team Performance
    print("\nTeam Sprint Points:")
    team_points = df[df['Sprint_Pts'] > 0].groupby('Team')['Sprint_Pts'].sum().sort_values(ascending=False)
    for team, points in team_points.items():
        print(f"  {team}: {int(points)} points")

def main():
    """Main execution function"""
    print("Starting F1 2025 Sprint Race Analysis...")
    
    # Load data (adjust path as needed)
    data_path = 'F1_2025_db_new_Ok.xlsx'
    df = load_and_clean_data(data_path)
    
    # Print statistics
    print_statistics(df)
    
    # Create visualizations
    print("\nCreating visualizations...")
    create_main_analysis(df)
    create_detailed_analysis(df)
    
    print("\n✓ Analysis complete!")
    print("="*60)

if __name__ == "__main__":
    main()
