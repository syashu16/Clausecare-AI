# ClauseCare EDA - Analysis Templates & Code Snippets

This file contains reusable code templates for expanding your EDA analysis.

## 📊 Common Analysis Templates

### 1. Text Length Distribution Analysis

```python
def analyze_text_length_distribution(df, text_column, title="Text Length Distribution"):
    """Analyze and visualize text length distribution"""
    
    # Calculate lengths
    df['word_count'] = df[text_column].fillna('').apply(lambda x: len(str(x).split()))
    df['char_count'] = df[text_column].fillna('').apply(lambda x: len(str(x)))
    
    # Create visualization
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))
    
    # Word count histogram
    axes[0, 0].hist(df['word_count'], bins=50, color=PRIMARY_COLOR, alpha=0.7, edgecolor='black')
    axes[0, 0].set_xlabel('Word Count')
    axes[0, 0].set_ylabel('Frequency')
    axes[0, 0].set_title(f'{title} - Word Count Distribution')
    axes[0, 0].grid(alpha=0.3)
    
    # Character count histogram
    axes[0, 1].hist(df['char_count'], bins=50, color=SECONDARY_COLOR, alpha=0.7, edgecolor='black')
    axes[0, 1].set_xlabel('Character Count')
    axes[0, 1].set_ylabel('Frequency')
    axes[0, 1].set_title(f'{title} - Character Count Distribution')
    axes[0, 1].grid(alpha=0.3)
    
    # Box plots
    axes[1, 0].boxplot([df['word_count']], labels=['Words'])
    axes[1, 0].set_ylabel('Count')
    axes[1, 0].set_title('Word Count Box Plot')
    axes[1, 0].grid(alpha=0.3)
    
    axes[1, 1].boxplot([df['char_count']], labels=['Characters'])
    axes[1, 1].set_ylabel('Count')
    axes[1, 1].set_title('Character Count Box Plot')
    axes[1, 1].grid(alpha=0.3)
    
    plt.tight_layout()
    plt.show()
    
    # Print statistics
    print(f"\n📊 {title} Statistics:")
    print(f"  Word Count - Mean: {df['word_count'].mean():.2f}, Median: {df['word_count'].median():.2f}")
    print(f"  Word Count - Std: {df['word_count'].std():.2f}, Max: {df['word_count'].max()}")
    print(f"  Char Count - Mean: {df['char_count'].mean():.2f}, Median: {df['char_count'].median():.2f}")
    print(f"  Char Count - Std: {df['char_count'].std():.2f}, Max: {df['char_count'].max()}")

# Usage:
# analyze_text_length_distribution(df, 'text_column_name', 'My Dataset')
```

### 2. Missing Value Analysis

```python
def analyze_missing_values(df, dataset_name="Dataset"):
    """Comprehensive missing value analysis with heatmap"""
    
    # Calculate missing percentages
    missing_percent = (df.isnull().sum() / len(df) * 100).sort_values(ascending=False)
    missing_percent = missing_percent[missing_percent > 0]
    
    if len(missing_percent) == 0:
        print(f"✅ {dataset_name}: No missing values found!")
        return
    
    # Create visualization
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Bar chart
    missing_percent.plot(kind='barh', ax=axes[0], color=WARNING_COLOR, alpha=0.8, edgecolor='black')
    axes[0].set_xlabel('Missing Percentage (%)')
    axes[0].set_title(f'{dataset_name} - Missing Values by Column')
    axes[0].grid(axis='x', alpha=0.3)
    
    # Heatmap
    sns.heatmap(df.isnull(), cbar=True, yticklabels=False, cmap='YlOrRd', ax=axes[1])
    axes[1].set_title(f'{dataset_name} - Missing Value Heatmap')
    
    plt.tight_layout()
    plt.show()
    
    # Print summary
    print(f"\n⚠️ {dataset_name} - Missing Value Summary:")
    for col, pct in missing_percent.items():
        print(f"  {col}: {pct:.2f}% ({int(len(df) * pct / 100)} / {len(df)})")

# Usage:
# analyze_missing_values(df, "IL-TUR Bail Dataset")
```

### 3. Correlation Analysis

```python
def analyze_correlations(df, numeric_columns=None):
    """Correlation analysis with heatmap"""
    
    # Select numeric columns
    if numeric_columns is None:
        numeric_df = df.select_dtypes(include=[np.number])
    else:
        numeric_df = df[numeric_columns]
    
    if numeric_df.shape[1] < 2:
        print("⚠️ Not enough numeric columns for correlation analysis")
        return
    
    # Calculate correlations
    corr_matrix = numeric_df.corr()
    
    # Create heatmap
    fig, ax = plt.subplots(figsize=(12, 10))
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, linewidths=1, cbar_kws={"shrink": 0.8}, ax=ax)
    ax.set_title('Feature Correlation Heatmap', fontweight='bold', fontsize=14, pad=20)
    
    plt.tight_layout()
    plt.show()
    
    # Print strong correlations
    print("\n🔗 Strong Correlations (|r| > 0.7):")
    for i in range(len(corr_matrix.columns)):
        for j in range(i+1, len(corr_matrix.columns)):
            if abs(corr_matrix.iloc[i, j]) > 0.7:
                print(f"  {corr_matrix.columns[i]} ↔ {corr_matrix.columns[j]}: {corr_matrix.iloc[i, j]:.3f}")

# Usage:
# analyze_correlations(df)
```

### 4. Category Distribution Analysis

```python
def analyze_category_distribution(df, category_column, top_n=20):
    """Analyze and visualize categorical distribution"""
    
    # Count values
    value_counts = df[category_column].value_counts().head(top_n)
    
    # Create visualization
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))
    
    # Horizontal bar chart
    colors = sns.color_palette("husl", len(value_counts))
    value_counts.plot(kind='barh', ax=axes[0], color=colors, alpha=0.8, edgecolor='black')
    axes[0].set_xlabel('Count')
    axes[0].set_title(f'Top {top_n} {category_column} Distribution')
    axes[0].grid(axis='x', alpha=0.3)
    
    # Pie chart (top 10)
    top_10 = value_counts.head(10)
    axes[1].pie(top_10, labels=top_10.index, autopct='%1.1f%%', startangle=90,
               colors=colors[:10], shadow=True)
    axes[1].set_title(f'Top 10 {category_column} Proportion')
    
    plt.tight_layout()
    plt.show()
    
    # Print statistics
    print(f"\n📊 {category_column} Statistics:")
    print(f"  Total unique values: {df[category_column].nunique()}")
    print(f"  Most common: {value_counts.index[0]} ({value_counts.iloc[0]} occurrences)")
    print(f"  Least common (in top {top_n}): {value_counts.index[-1]} ({value_counts.iloc[-1]} occurrences)")

# Usage:
# analyze_category_distribution(df, 'clause_type', top_n=20)
```

### 5. Language Distribution Analysis (for Multilingual Datasets)

```python
def analyze_language_distribution(df, language_column):
    """Analyze multilingual dataset language distribution"""
    
    # Count languages
    lang_counts = df[language_column].value_counts()
    
    # Create visualization
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # Bar chart
    colors = sns.color_palette("husl", len(lang_counts))
    lang_counts.plot(kind='bar', ax=axes[0, 0], color=colors, alpha=0.8, edgecolor='black')
    axes[0, 0].set_ylabel('Sample Count')
    axes[0, 0].set_title('Language Distribution')
    axes[0, 0].grid(axis='y', alpha=0.3)
    axes[0, 0].tick_params(axis='x', rotation=45)
    
    # Pie chart
    axes[0, 1].pie(lang_counts, labels=lang_counts.index, autopct='%1.1f%%', 
                   startangle=90, colors=colors, shadow=True)
    axes[0, 1].set_title('Language Proportion')
    
    # Treemap (using bar chart as approximation)
    lang_counts_sorted = lang_counts.sort_values(ascending=True)
    axes[1, 0].barh(range(len(lang_counts_sorted)), lang_counts_sorted.values,
                    color=colors[:len(lang_counts_sorted)][::-1], alpha=0.8, edgecolor='black')
    axes[1, 0].set_yticks(range(len(lang_counts_sorted)))
    axes[1, 0].set_yticklabels(lang_counts_sorted.index)
    axes[1, 0].set_xlabel('Sample Count')
    axes[1, 0].set_title('Language Hierarchy (Sorted)')
    axes[1, 0].grid(axis='x', alpha=0.3)
    
    # Coverage percentage
    total = lang_counts.sum()
    coverage_pct = (lang_counts.cumsum() / total * 100).values
    axes[1, 1].plot(range(1, len(coverage_pct) + 1), coverage_pct, 
                    marker='o', linewidth=2, color=PRIMARY_COLOR)
    axes[1, 1].fill_between(range(1, len(coverage_pct) + 1), coverage_pct, alpha=0.3)
    axes[1, 1].set_xlabel('Number of Languages')
    axes[1, 1].set_ylabel('Cumulative Coverage (%)')
    axes[1, 1].set_title('Cumulative Language Coverage')
    axes[1, 1].grid(alpha=0.3)
    axes[1, 1].axhline(y=80, color='red', linestyle='--', label='80% coverage')
    axes[1, 1].legend()
    
    plt.tight_layout()
    plt.show()
    
    # Print statistics
    print(f"\n🌐 Language Distribution Statistics:")
    print(f"  Total languages: {len(lang_counts)}")
    print(f"  Most common: {lang_counts.index[0]} ({lang_counts.iloc[0]} samples, {lang_counts.iloc[0]/total*100:.1f}%)")
    print(f"  Least common: {lang_counts.index[-1]} ({lang_counts.iloc[-1]} samples, {lang_counts.iloc[-1]/total*100:.1f}%)")
    print(f"  Imbalance ratio: {lang_counts.iloc[0] / lang_counts.iloc[-1]:.2f}:1")

# Usage:
# analyze_language_distribution(df, 'language')
```

### 6. Quick Statistical Summary

```python
def quick_statistical_summary(df, dataset_name="Dataset"):
    """Generate comprehensive statistical summary"""
    
    print("="*70)
    print(f"📊 STATISTICAL SUMMARY: {dataset_name}")
    print("="*70)
    
    # Basic info
    print(f"\n🔢 Basic Information:")
    print(f"  Rows: {len(df):,}")
    print(f"  Columns: {len(df.columns)}")
    print(f"  Memory: {df.memory_usage(deep=True).sum() / (1024**2):.2f} MB")
    print(f"  Duplicates: {df.duplicated().sum():,} ({df.duplicated().sum()/len(df)*100:.2f}%)")
    
    # Data types
    print(f"\n📝 Data Types:")
    for dtype, count in df.dtypes.value_counts().items():
        print(f"  {dtype}: {count} columns")
    
    # Missing values
    missing_total = df.isnull().sum().sum()
    missing_pct = missing_total / (df.shape[0] * df.shape[1]) * 100
    print(f"\n⚠️ Missing Values:")
    print(f"  Total: {missing_total:,} ({missing_pct:.2f}%)")
    if missing_total > 0:
        print(f"  Columns with missing: {(df.isnull().sum() > 0).sum()}")
    
    # Numeric columns summary
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    if len(numeric_cols) > 0:
        print(f"\n🔢 Numeric Columns Summary:")
        print(df[numeric_cols].describe().T.round(2))
    
    # Categorical columns summary
    cat_cols = df.select_dtypes(include=['object']).columns
    if len(cat_cols) > 0:
        print(f"\n📋 Categorical Columns Summary:")
        for col in cat_cols[:5]:  # Show first 5
            print(f"  {col}: {df[col].nunique()} unique values")
    
    print("="*70)

# Usage:
# quick_statistical_summary(df, "MILPaC Acts Dataset")
```

### 7. Word Cloud Generation

```python
def generate_wordcloud(text_series, title="Word Cloud", stopwords=None):
    """Generate word cloud from text series"""
    
    # Combine all text
    all_text = ' '.join(text_series.fillna('').astype(str))
    
    # Generate word cloud
    wordcloud = WordCloud(width=1600, height=800, 
                         background_color='white',
                         stopwords=stopwords,
                         max_words=100,
                         colormap='viridis').generate(all_text)
    
    # Display
    fig, ax = plt.subplots(figsize=(16, 8))
    ax.imshow(wordcloud, interpolation='bilinear')
    ax.axis('off')
    ax.set_title(title, fontweight='bold', fontsize=16, pad=20)
    
    plt.tight_layout()
    plt.show()
    
    # Top words
    word_freq = Counter(all_text.split())
    print(f"\n🔤 Top 20 Words in {title}:")
    for word, freq in word_freq.most_common(20):
        if len(word) > 3:  # Skip short words
            print(f"  {word}: {freq}")

# Usage:
# generate_wordcloud(df['text_column'], "Legal Terms Word Cloud")
```

---

## 🎯 Quick Analysis Workflow

### For IL-TUR Dataset:

```python
# 1. Load specific subset
bail_df = pd.DataFrame(iltur_datasets['bail']['train'])

# 2. Quick overview
quick_statistical_summary(bail_df, "IL-TUR Bail Dataset")

# 3. Text analysis
if 'text' in bail_df.columns:
    analyze_text_length_distribution(bail_df, 'text', "IL-TUR Bail")
    generate_wordcloud(bail_df['text'], "IL-TUR Bail Legal Terms")

# 4. Language analysis
if 'language' in bail_df.columns:
    analyze_language_distribution(bail_df, 'language')

# 5. Missing values
analyze_missing_values(bail_df, "IL-TUR Bail")
```

### For CUAD Dataset:

```python
# 1. Load train split
cuad_df = pd.DataFrame(cuad_dataset['train'])

# 2. Quick overview
quick_statistical_summary(cuad_df, "CUAD Training Set")

# 3. Context analysis
if 'context' in cuad_df.columns:
    analyze_text_length_distribution(cuad_df, 'context', "CUAD Contracts")

# 4. Question analysis
if 'question' in cuad_df.columns:
    analyze_category_distribution(cuad_df, 'question', top_n=20)
```

### For MILPaC Dataset:

```python
# For each MILPaC subset
for name, df in milpac_datasets.items():
    print(f"\n{'='*70}")
    print(f"Analyzing: {name}")
    print('='*70)
    
    # 1. Overview
    quick_statistical_summary(df, f"MILPaC {name}")
    
    # 2. Language distribution
    if 'language' in df.columns or 'source_lang' in df.columns:
        lang_col = 'language' if 'language' in df.columns else 'source_lang'
        analyze_language_distribution(df, lang_col)
    
    # 3. Text analysis
    text_cols = [col for col in df.columns if 'text' in col.lower() or 'translation' in col.lower()]
    for col in text_cols[:2]:  # First 2 text columns
        analyze_text_length_distribution(df, col, f"MILPaC {name} - {col}")
```

---

## 💾 Saving Visualizations

```python
# Save with timestamp
from datetime import datetime

def save_plot(filename, viz_type='overview'):
    """Save current plot with proper naming"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    save_path = VIZ_PATHS[viz_type] / f"{filename}_{timestamp}.png"
    plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"✅ Saved: {save_path}")

# Usage after creating a plot:
# plt.figure()
# ... create your plot ...
# save_plot('my_analysis', 'iltur')
```

---

## 📈 Performance Tips

1. **For large datasets, sample first:**
```python
df_sample = df.sample(n=min(10000, len(df)))  # Max 10k rows
analyze_text_length_distribution(df_sample, 'text')
```

2. **Use progress bars for slow operations:**
```python
from tqdm import tqdm
tqdm.pandas()

df['word_count'] = df['text'].progress_apply(lambda x: len(str(x).split()))
```

3. **Clear memory after heavy operations:**
```python
import gc

# After processing a large dataset
del large_df
gc.collect()
```

---

## 🎨 Color Schemes

```python
# Professional color palettes
COLORS_BLUE = ['#003f5c', '#2f4b7c', '#665191', '#a05195', '#d45087', '#f95d6a', '#ff7c43', '#ffa600']
COLORS_GREEN = ['#004c6d', '#00617f', '#00788a', '#008f8c', '#00a786', '#3bbc75', '#84ce5c', '#d7df23']
COLORS_PURPLE = ['#440154', '#472d7b', '#3b528b', '#2c728e', '#21918c', '#27ad81', '#5ec962', '#aadc32']

# Usage:
# plt.bar(x, y, color=COLORS_BLUE)
```

---

**Pro Tip:** Copy-paste these templates into your notebooks and customize them for your specific analysis needs!
