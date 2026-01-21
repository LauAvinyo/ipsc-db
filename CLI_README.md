# Database CLI

A unified command-line interface for managing your research database.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

The CLI uses a unified structure with subcommands for each resource:

```bash
python cli.py <resource> <command> [options]
```

### Examples

**Species:**
```bash
# List all species
python cli.py species list

# List with limit and filter
python cli.py species list --limit 50 --kingdom Animalia

# Get species by ID
python cli.py species get HOMSAP

# Search species
python cli.py species search "Homo"

# Count species
python cli.py species count

# Clear all species (with confirmation)
python cli.py species clear

# Clear all species (skip confirmation)
python cli.py species clear --confirm
```

**Animals** (when model is active):
```bash
python cli.py animals list
python cli.py animals get <animal_id>
```

**Tissues** (when model is active):
```bash
python cli.py tissues list
python cli.py tissues get <tissue_id>
```

**Samples** (when model is active):
```bash
python cli.py samples list
python cli.py samples get <sample_id>
```

**Experiments** (when model is active):
```bash
python cli.py experiments list
python cli.py experiments list --type WGS
python cli.py experiments get <experiment_id>
```

**Initialize database:**
```bash
python cli.py init
```

## Architecture

The CLI follows best practices:

- **Single unified CLI** (`cli.py`) - One entry point for all operations
- **Modular commands** (`cli/commands.py`) - Separate subcommands for each resource
- **Shared utilities** (`cli/utils.py`) - Reusable formatting and helper functions
- **Easy to extend** - Just add new commands to `cli/commands.py` and register in `cli.py`

## Adding New Resources

1. Uncomment/activate the model in `models.py`
2. Add commands to `cli/commands.py` following the existing pattern
3. The commands are already registered in `cli.py` (or add if new)

Example pattern:
```python
@new_resource_app.command()
def list(limit: int = typer.Option(100, "--limit", "-l")):
    """List all items."""
    init_db()
    with Session(engine) as session:
        # Your code here
        pass
```

## Benefits

✅ **Single CLI** - One tool for everything  
✅ **Consistent interface** - Same commands across all resources  
✅ **Easy to extend** - Add new resources without changing structure  
✅ **DRY code** - Shared utilities reduce duplication  
✅ **Type-safe** - Uses Typer for validation and help

