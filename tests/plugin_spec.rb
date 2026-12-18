# frozen_string_literal: true

require 'json'

# This plugin's tests, run with `./bin/trmnlp test` (add `--report report` for a page of every screen it drew).
# Docs: https://github.com/usetrmnl/trmnlp/blob/main/docs/testing.md
RSpec.describe 'Devel TRMNL' do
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
      'custom_title' => 'Devel TRMNL'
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
        expect(screen).to have_no_overflow(except: '.highcharts-container')
        expect(screen).to have_no_problems
      end
    end

    it 'renders cleanly at large text scale without overflow' do
      screen = trmnl.render(view: 'full', text_scale: 'large', mocks:, custom_fields:)
      expect(screen).to have_text('42')
      expect(screen).to have_no_overflow(except: '.highcharts-container')
      expect(screen).to have_no_problems
    end

    it 'hides secondary metrics when show_details is disabled' do
      screen = trmnl.render(view: 'full', mocks:, custom_fields: custom_fields.merge('show_details' => 'false'))
      expect(screen).to have_text('42')
      expect(screen).not_to have_text('Metric 1')
      expect(screen).to have_no_overflow(except: '.highcharts-container')
    end

    # trmy flags CSS `...` truncation from `data-clamp`, which `have_no_cut_text` alone does not catch.
    # Test the longest realistic string across devices and orientations to verify full text visibility.
    context 'with worst-case long strings across devices and orientations' do
      let(:long_title) { 'Quarterly   Infrastructure   Summary' }
      let(:normalized_title) { long_title.gsub(/\s+/, ' ') }
      let(:worst_case_variables) { sample_data.merge('title' => long_title) }

      %w[amazon_kindle_2024 og_png v2].each do |device|
        %w[landscape portrait].each do |orientation|
          %w[full half_horizontal half_vertical quadrant].each do |view|
            it "renders full text without truncation on #{device} (#{orientation}, #{view})" do
              screen = trmnl.render(
                view:,
                device:,
                orientation:,
                variables: worst_case_variables,
                custom_fields:
              )
              expect(screen.text.gsub(/\s+/, ' ')).to include(normalized_title)
              expect(screen).to have_no_cut_text
              expect(screen).to have_no_overflow(except: '.highcharts-container')
              expect(screen).to have_no_problems
            end
          end
        end
      end
    end

    # Parameterize across plugin states/modes on both OG and TRMNL X across all 4 views
    # rather than testing only the single default seed.
    context 'across state variations on OG and TRMNL X' do
      [
        { status: 'success', status_label: 'Online' },
        { status: 'warning', status_label: 'Degraded' },
        { status: 'error', status_label: 'Offline' }
      ].each do |variant|
        %w[og_png v2].each do |device|
          %w[full half_horizontal half_vertical quadrant].each do |view|
            it "renders #{variant[:status]} state on #{device} (#{view})" do
              variant_variables = sample_data.merge(
                'status' => variant[:status],
                'status_label' => variant[:status_label]
              )
              screen = trmnl.render(view:, device:, variables: variant_variables, custom_fields:)
              expect(screen).to have_text('42')
              expect(screen).to have_no_cut_text
              expect(screen).to have_no_overflow(except: '.highcharts-container')
              expect(screen).to have_no_problems
            end
          end
        end
      end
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

  # Stress-test realistic data edge cases across devices, orientations, and all 4 views.
  # Output is parsed by `scripts/generate-layout-tests-md.js` to build `tests/LAYOUT_TESTS.md`.
  context 'data variation scenarios' do
    scenarios = [
      {
        id: 'empty',
        label: 'Empty / no-data state',
        payload: { 'has_data' => false },
        fields: {},
        expected_text: 'SETUP'
      },
      {
        id: 'minimal',
        label: 'Minimal / ultra-short values',
        payload: {
          'has_data' => true,
          'title' => 'OK',
          'value' => '1',
          'status' => 'success',
          'status_label' => 'Up',
          'status_description' => 'OK',
          'metadata' => '1m',
          'detail_1' => '1',
          'detail_2' => '2',
          'detail_3' => '3'
        },
        fields: {},
        expected_text: 'OK'
      },
      {
        id: 'long_text',
        label: 'Very long text & unbreakable words',
        payload: {
          'has_data' => true,
          'title' => 'Supercalifragilistic Infrastructure Telemetry Summary Report',
          'value' => 'Synchronization',
          'status' => 'warning',
          'status_label' => 'Degraded',
          'status_description' => 'Microservices orchestration pipeline experiencing elevated latency across us-east-1.',
          'metadata' => 'Updated 15m ago',
          'detail_1' => '100,000',
          'detail_2' => '99.99%',
          'detail_3' => '1,234ms'
        },
        fields: {},
        expected_text: 'Supercalifragilistic'
      },
      {
        id: 'dense',
        label: 'Dense / high-volume data',
        payload: {
          'has_data' => true,
          'title' => 'Active Requests Per Minute',
          'value' => '999,999',
          'status' => 'success',
          'status_label' => 'Peak Traffic',
          'status_description' => 'All 12 regional edge clusters healthy with 99.98% cache hit ratio.',
          'metadata' => 'Synced 12:45 UTC',
          'detail_1' => '12,345',
          'detail_2' => '99.98%',
          'detail_3' => '450 ms'
        },
        fields: {},
        expected_text: '999,999'
      },
      {
        id: 'toggled',
        label: 'Alternate formats & custom field toggles',
        payload: {
          'has_data' => true,
          'title' => 'Fallback Instance Title',
          'value' => '0%',
          'status' => 'error',
          'status_label' => 'Offline',
          'status_description' => 'Secondary details hidden via custom_fields toggle.',
          'metadata' => '23:59',
          'detail_1' => '0',
          'detail_2' => '0',
          'detail_3' => '0'
        },
        fields: { 'show_details' => 'false', 'custom_title' => '' },
        expected_text: '0%'
      },
      {
        id: 'dark_mode',
        label: 'Dark mode (inverted palette)',
        payload: {},
        fields: {},
        dark_mode: true,
        expected_text: 'Example Value'
      }
    ]

    targets = %w[og_png og_bwry v2 frame]

    scenarios.each do |scenario|
      context "[#{scenario[:id]}] #{scenario[:label]}" do
        targets.each do |device|
          %w[landscape portrait].each do |orientation|
            %w[full half_horizontal half_vertical quadrant].each do |view|
              it "renders on #{device} (#{orientation}, #{view})" do
                render_opts = {
                  view:,
                  device:,
                  orientation:,
                  variables: sample_data.merge(scenario[:payload]),
                  custom_fields: custom_fields.merge(scenario[:fields])
                }
                render_opts[:palette] = 'color-6a' if device == 'frame'
                render_opts[:dark_mode] = true if scenario[:dark_mode]
                screen = trmnl.render(**render_opts)
                expect(screen.text.gsub(/\s+/, ' ')).to include(scenario[:expected_text])
                expect(screen).to have_no_cut_text
                expect(screen).to have_no_overflow(except: '.highcharts-container')
                expect(screen).to have_no_problems
              end
            end
          end
        end
      end
    end
  end
end
