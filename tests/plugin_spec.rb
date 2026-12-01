# frozen_string_literal: true

require 'json'

# This plugin's tests, run with `./bin/trmnlp test` (add `--report report` for a page of every screen it drew).
# Docs: https://github.com/usetrmnl/trmnlp/blob/main/docs/testing.md
RSpec.describe 'Example Plugin' do
  let(:sample_data) do
    JSON.parse(File.read(File.expand_path('../assets/demo/sample-data.json', __dir__)))
  end

  # Canned answers for the requests the plugin makes, its polling urls and its transform's own.
  let(:mocks) do
    {
      'https://trmnl.com/custom_plugin_example_data.json' => {
        json: sample_data
      }
    }
  end

  # The values of the custom fields in src/settings.yml to test with.
  # Note: TRMNL saves boolean fields as strings ("true" / "false").
  let(:custom_fields) do
    {
      'show_details' => 'true',
      'custom_title' => 'Example Plugin'
    }
  end

  # Every view on TRMNL's devices (OG 1-bit/2-bit, X, landscape & portrait), dark mode,
  # API failures, select/boolean options, cut text, blank screens, leaked values, and transform limits.
  it_behaves_like 'a publishable recipe'

  context 'with sample data' do
    %w[full half_horizontal half_vertical quadrant].each do |view|
      it "renders the #{view} view without overflow or problems" do
        screen = trmnl.render(view:, mocks:, custom_fields:)
        expect(screen).to have_text('Example Value')
        expect(screen).to have_text('42')
        expect(screen).to have_no_overflow
        expect(screen).to have_no_problems
      end
    end

    it 'renders cleanly at large text scale without overflow' do
      screen = trmnl.render(view: 'full', text_scale: 'large', mocks:, custom_fields:)
      expect(screen).to have_text('42')
      expect(screen).to have_no_overflow
      expect(screen).to have_no_problems
    end

    it 'hides secondary metrics when show_details is disabled' do
      screen = trmnl.render(view: 'full', mocks:, custom_fields: custom_fields.merge('show_details' => 'false'))
      expect(screen).to have_text('42')
      expect(screen).not_to have_text('Metric 1')
      expect(screen).to have_no_overflow
    end
  end

  # Optional pixel-for-pixel visual regression snapshot:
  # Record once with `./bin/trmnlp test --update` (or the workflow's update_snapshots dispatch)
  # and commit tests/snapshots/.
  #
  # it 'matches the recorded full-view snapshot' do
  #   screen = trmnl.render(view: 'full', now: '2026-11-30T12:00:00Z', mocks:, custom_fields:)
  #   expect(screen).to match_snapshot
  # end
end
