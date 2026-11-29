"""Exercise completed configuration infrastructure, never certify the server core."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

BINARY=Path(os.environ['TASKD_BINARY']).resolve()

class ConfigTests(unittest.TestCase):
    def run_config(self,text):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'config.ini'
            path.write_text(text,encoding='utf-8')
            return subprocess.run([str(BINARY),'--check-config',str(path)],capture_output=True,text=True,timeout=3)

    def rejected(self,text):
        result=self.run_config(text)
        self.assertEqual(result.returncode,2,result.stdout)
        self.assertTrue(result.stderr)
        self.assertEqual(result.stdout,'')

    def test_defaults_are_real_normalized_values(self):
        result=self.run_config('')
        self.assertEqual(result.returncode,0,result.stderr)
        data=json.loads(result.stdout)
        self.assertEqual((data['host'],data['workers'],data['port'],data['max_frame']),('127.0.0.1',4,9090,65536))

    def test_all_fields_parse_transactionally(self):
        result=self.run_config('''[server]
host=127.0.0.1
port=0
workers=2
max_connections=8
queue_capacity=16
max_frame=1024
recv_limit=4096
send_limit=8192
idle_timeout_ms=100
task_timeout_ms=200
shutdown_grace_ms=300
''')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout),dict(host='127.0.0.1',port=0,workers=2,max_connections=8,
            queue_capacity=16,max_frame=1024,recv_limit=4096,send_limit=8192,idle_timeout_ms=100,task_timeout_ms=200,shutdown_grace_ms=300))

    def test_whitespace_comments_and_no_final_newline(self):
        result=self.run_config(' ; comment\n# comment\n \n [server] \n workers = 3')
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(json.loads(result.stdout)['workers'],3)

    def test_unknown_key_rejected(self): self.rejected('[server]\nworkres=3\n')
    def test_duplicate_key_rejected(self): self.rejected('[server]\nworkers=2\nworkers=3\n')
    def test_unknown_section_rejected(self): self.rejected('[secret]\nworkers=3\n')
    def test_duplicate_section_rejected(self): self.rejected('[server]\n[server]\n')
    def test_key_outside_section_rejected(self): self.rejected('workers=3\n')
    def test_missing_equals_rejected(self): self.rejected('[server]\nworkers 3\n')
    def test_public_listen_address_rejected(self): self.rejected('[server]\nhost=0.0.0.0\n')
    def test_empty_numeric_rejected(self): self.rejected('[server]\nworkers=\n')
    def test_negative_numeric_rejected(self): self.rejected('[server]\nworkers=-1\n')
    def test_trailing_numeric_garbage_rejected(self): self.rejected('[server]\nworkers=4x\n')
    def test_uint64_overflow_rejected(self): self.rejected('[server]\nworkers=99999999999999999999999999\n')
    def test_uint32_overflow_rejected(self): self.rejected('[server]\nworkers=4294967296\n')
    def test_port_overflow_rejected(self): self.rejected('[server]\nport=65536\n')
    def test_worker_bound_rejected(self): self.rejected('[server]\nworkers=33\n')
    def test_connection_bound_rejected(self): self.rejected('[server]\nmax_connections=1025\n')
    def test_queue_bound_rejected(self): self.rejected('[server]\nqueue_capacity=4097\n')
    def test_frame_bound_rejected(self): self.rejected('[server]\nmax_frame=65537\n')
    def test_receive_buffer_too_small_rejected(self): self.rejected('[server]\nrecv_limit=4\n')
    def test_send_buffer_too_large_rejected(self): self.rejected('[server]\nsend_limit=1048577\n')
    def test_global_buffer_budget_rejected(self): self.rejected('[server]\nmax_connections=1024\nrecv_limit=1048576\nsend_limit=1048576\n')
    def test_idle_timeout_bound_rejected(self): self.rejected('[server]\nidle_timeout_ms=3600001\n')
    def test_task_timeout_bound_rejected(self): self.rejected('[server]\ntask_timeout_ms=600001\n')
    def test_shutdown_bound_rejected(self): self.rejected('[server]\nshutdown_grace_ms=60001\n')
    def test_oversized_line_rejected(self): self.rejected('#'+'x'*512+'\n')
    def test_total_file_budget_rejected(self): self.rejected(('#'+'x'*100+'\n')*700)
    def test_embedded_nul_rejected(self): self.rejected('[server]\nworkers=4\x00ignored\n')
    def test_directory_read_error_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            result=subprocess.run([str(BINARY),'--check-config',directory],capture_output=True,text=True,timeout=3)
        self.assertEqual(result.returncode,2)
        self.assertIn('read error',result.stderr)

    def test_missing_config_reports_error(self):
        result=subprocess.run([str(BINARY),'--check-config','/nonexistent/taskd-config'],capture_output=True,text=True,timeout=3)
        self.assertEqual(result.returncode,2)
        self.assertIn('cannot open',result.stderr)

    def test_initial_server_stub_contract_when_source_unchanged(self):
        core=(Path(__file__).resolve().parents[1]/'src/core.c').read_text()
        run_body=core.split('int taskd_run(',1)[-1]
        if 'TODO(LAB-49)' not in run_body or 'errno = ENOSYS; return -1' not in run_body:
            return  # Edited core must pass separate strict acceptance; this checks initial stub only.
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'config'
            path.write_text('')
            result=subprocess.run([str(BINARY),'--config',str(path)],capture_output=True,text=True,timeout=3)
        self.assertEqual(result.returncode,77)
        self.assertIn('NOT_IMPLEMENTED',result.stderr)

    def test_production_rejects_test_hooks(self):
        result=subprocess.run([str(BINARY),'--config','unused','--test-control','/tmp/not-created'],capture_output=True,text=True,timeout=3)
        self.assertEqual(result.returncode,2)
        self.assertIn('unavailable',result.stderr)

    def frontend(self,*arguments):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'config.ini'
            path.write_text('')
            argv=[value.replace('{config}',str(path)) for value in arguments]
            return subprocess.run([str(BINARY),*argv],capture_output=True,text=True,timeout=3)

    def test_help_is_explicit_success(self):
        result=self.frontend('--help')
        self.assertEqual(result.returncode,0)
        self.assertIn('taskd --config',result.stdout)

    def test_help_output_error_is_nonzero(self):
        with open('/dev/full','wb') as full:
            result=subprocess.run([str(BINARY),'--help'],stdout=full,stderr=subprocess.PIPE,timeout=3)
        self.assertEqual(result.returncode,2)
        self.assertIn(b'help output failed',result.stderr)

    def test_help_with_extra_argument_rejected(self):
        self.assertEqual(self.frontend('--help','extra').returncode,2)

    def test_missing_all_arguments_rejected(self):
        self.assertEqual(self.frontend().returncode,2)

    def test_unknown_frontend_option_rejected(self):
        self.assertEqual(self.frontend('--unknown').returncode,2)

    def test_missing_config_option_value_rejected(self):
        self.assertEqual(self.frontend('--config').returncode,2)

    def test_duplicate_config_option_rejected(self):
        self.assertEqual(self.frontend('--config','{config}','--config','{config}').returncode,2)

    def test_port_missing_value_rejected(self):
        self.assertEqual(self.frontend('--port').returncode,2)

    def test_empty_port_rejected(self):
        self.assertEqual(self.frontend('--config','{config}','--port','').returncode,2)

    def test_signed_port_rejected(self):
        self.assertEqual(self.frontend('--config','{config}','--port','-1').returncode,2)

    def test_port_above_uint16_rejected(self):
        self.assertEqual(self.frontend('--config','{config}','--port','65536').returncode,2)

    def test_port_ulong_overflow_rejected(self):
        self.assertEqual(self.frontend('--config','{config}','--port','999999999999999999999999999').returncode,2)

    def test_duplicate_port_rejected(self):
        self.assertEqual(self.frontend('--config','{config}','--port','0','--port','1').returncode,2)

    def test_check_config_cannot_silently_apply_port_override(self):
        self.assertEqual(self.frontend('--check-config','{config}','--port','0').returncode,2)

    def test_valid_zero_port_reaches_initial_core(self):
        core=(Path(__file__).resolve().parents[1]/'src/core.c').read_text().split('int taskd_run(',1)[-1]
        if 'TODO(LAB-49)' not in core or 'errno = ENOSYS; return -1' not in core: return
        result=self.frontend('--port','0','--config','{config}')
        self.assertEqual(result.returncode,77)
        self.assertIn('NOT_IMPLEMENTED',result.stderr)

    def test_config_json_output_io_error_is_nonzero(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'config';path.write_text('')
            with open('/dev/full','wb') as full:
                result=subprocess.run([str(BINARY),'--check-config',str(path)],stdout=full,stderr=subprocess.PIPE,timeout=3)
        self.assertEqual(result.returncode,2)

if __name__=='__main__': unittest.main()
