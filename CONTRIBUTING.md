# Contributing to Animal Vision Simulator

Thank you for considering contributing to Animal Vision Simulator! 🎉

## How to Contribute

### Reporting Bugs

If you find a bug, please create an issue with:
- Clear description of the problem
- Steps to reproduce
- Expected vs actual behavior
- Screenshots if applicable
- Your environment (OS, Python version)

### Suggesting Features

Feature requests are welcome! Please:
- Check existing issues first
- Explain the use case
- Describe the expected behavior
- Consider implementation challenges

### Code Contributions

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/your-feature-name`
3. **Make your changes**
4. **Test thoroughly**:
   ```bash
   python test_profiles.py
   python test_fixes.py
   python main.py  # Manual testing
   ```
5. **Commit with clear messages**: `git commit -m "Add: feature description"`
6. **Push to your fork**: `git push origin feature/your-feature-name`
7. **Open a Pull Request**

### Code Style

- Follow PEP 8 for Python code
- Use type hints where appropriate
- Add docstrings to functions and classes
- Comment complex logic
- Keep functions focused and modular

### Adding New Animal Profiles

To add a new animal:

1. **Research the vision science**:
   - Cone cell types and peak wavelengths
   - Field of view measurements
   - Visual acuity data
   - UV/IR sensitivity

2. **Add to `animal_profiles.py`**:
   ```python
   YOUR_ANIMAL = VisionProfile(
       name="your_animal",
       common_name="Your Animal",
       cone_peaks=[peak1, peak2, peak3],  # nm
       fov_horizontal=180,  # degrees
       fov_vertical=120,    # degrees
       # ... other parameters
   )
   ```

3. **Add to `ALL_PROFILES` dictionary**
4. **Test the profile**:
   ```bash
   python test_profiles.py
   ```

5. **Update documentation**:
   - Add to README.md
   - Update animal count
   - Document special characteristics

### Testing

All contributions should:
- Not break existing functionality
- Pass all existing tests
- Include tests for new features
- Work with the GUI and batch processing

### Pull Request Guidelines

Good PRs:
- Have a clear title and description
- Reference related issues
- Include tests
- Update documentation
- Have focused commits
- Pass all tests

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/animal-vision-simulator.git
cd animal-vision-simulator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests
python test_profiles.py
python test_fixes.py

# Run application
python main.py
```

## Questions?

Feel free to:
- Open an issue for discussion
- Join GitHub Discussions
- Reach out to maintainers

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Help others learn and grow
- Focus on what's best for the community

Thank you for helping make Animal Vision Simulator better! 🐾
