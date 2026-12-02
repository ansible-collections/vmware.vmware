from __future__ import absolute_import, division, print_function
__metaclass__ = type

import sys
import pytest
from unittest.mock import ANY

from pyVmomi import vim, vmodl

from ansible_collections.vmware.vmware.plugins.modules.esxi_host import (
    VmwareHost,
    main as module_main
)
from ansible_collections.vmware.vmware.plugins.module_utils.clients.pyvmomi import (
    PyvmomiClient
)
from ...common.utils import (
    run_module, ModuleTestCase
)
from ...common.vmware_object_mocks import (
    create_mock_vsphere_object,
    MockVsphereTask
)

pytestmark = pytest.mark.skipif(
    sys.version_info < (2, 7), reason="requires python2.7 or higher"
)


class TestEsxiHost(ModuleTestCase):

    def __prepare(self, mocker):
        mocker.patch.object(PyvmomiClient, 'connect_to_api', return_value=(mocker.Mock(), mocker.Mock()))
        self.test_esxi = create_mock_vsphere_object()
        self.test_esxi.runtime.inMaintenanceMode = True
        self.mock_cluster = mocker.Mock()
        self.mock_folder = mocker.Mock()
        self.mock_folder._GetMoId.return_value = '1'

        mocker.patch.object(VmwareHost, 'get_datacenter_by_name_or_moid')
        mocker.patch.object(VmwareHost, 'get_cluster_by_name_or_moid', return_value=self.mock_cluster)
        mocker.patch.object(VmwareHost, 'get_folder_by_absolute_path', return_value=self.mock_folder)

    def test_no_change(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = self.mock_cluster
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)
        module_args = dict(
            cluster='foo',
            datacenter='foo',
            esxi_host_name=self.test_esxi.name,
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is False

        self.test_esxi.parent.parent = self.mock_folder
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)
        module_args = dict(
            datacenter='foo',
            folder='bar',
            esxi_host_name=self.test_esxi.name,
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is False

        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=None)

        module_args = dict(
            cluster='foo',
            datacenter='foo',
            esxi_host_name=self.test_esxi.name,
            state='absent'
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is False

    def test_state_present(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = self.mock_folder
        self.mock_folder.AddStandaloneHost.return_value = MockVsphereTask()
        self.mock_folder.AddStandaloneHost.return_value.info.result = self.test_esxi
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=None)
        module_args = dict(
            datacenter='foo',
            folder="foo/vm/bar",
            esxi_host_name=self.test_esxi.name,
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        assert 'result' not in result['result']
        self.mock_folder.AddStandaloneHost.assert_called_once_with(
            spec=ANY, license=None, compResSpec=None, addConnected=True
        )

    def test_state_present_cluster(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = self.mock_cluster
        self.mock_cluster.AddHost_Task.return_value = MockVsphereTask()
        self.mock_cluster.AddHost_Task.return_value.info.result = self.test_esxi
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=None)
        module_args = dict(
            datacenter='foo',
            cluster='foo',
            esxi_host_name=self.test_esxi.name,
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        assert result['host']['moid'] == self.test_esxi._GetMoId()
        self.mock_cluster.AddHost_Task.assert_called_once_with(
            spec=ANY, license=None, resourcePool=None, asConnected=True
        )

    def test_state_present_task_failure(self, mocker):
        self.__prepare(mocker)

        self.mock_folder.AddStandaloneHost.side_effect = vmodl.RuntimeFault(msg='boom')
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=None)
        module_args = dict(
            datacenter='foo',
            folder="foo/vm/bar",
            esxi_host_name=self.test_esxi.name,
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args, expect_success=False)
        assert result['msg'] == "vSphere task 'add host %s' failed: boom" % self.test_esxi.name
        assert result['error_code'] == 'VIM_FAULT'

    def test_state_present_move(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = self.mock_folder
        self.mock_cluster.MoveHostInto_Task.return_value = MockVsphereTask()
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)
        module_args = dict(
            cluster='foo',
            datacenter='foo',
            esxi_host_name=self.test_esxi.name,
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.mock_cluster.MoveHostInto_Task.assert_called_once_with(host=self.test_esxi, resourcePool=None)

    def test_state_present_move_to_folder(self, mocker):
        self.__prepare(mocker)
        self.mock_folder.MoveIntoFolder_Task.return_value = MockVsphereTask()
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)
        module_args = dict(
            datacenter='foo',
            folder="foo/vm/bar",
            esxi_host_name=self.test_esxi.name,
            esxi_username="foo",
            esxi_password="foo"
        )

        # host is standalone (parent is a compute resource), so the compute resource is moved
        self.test_esxi.parent = mocker.Mock()
        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.mock_folder.MoveIntoFolder_Task.assert_called_once_with(list=[self.test_esxi.parent])

        # host is in a cluster, so the host itself is moved
        self.mock_folder.MoveIntoFolder_Task.reset_mock()
        self.test_esxi.parent = mocker.Mock(spec=vim.ClusterComputeResource)
        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.mock_folder.MoveIntoFolder_Task.assert_called_once_with(list=[self.test_esxi])

    def test_state_absent(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = self.mock_folder
        self.mock_folder.Destroy_Task.return_value = MockVsphereTask()
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)
        module_args = dict(
            datacenter='foo',
            folder="foo/vm/bar",
            esxi_host_name=self.test_esxi.name,
            state='absent',
            esxi_username="foo",
            esxi_password="foo"
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.mock_folder.Destroy_Task.assert_called_once_with()

    def test_state_absent_cluster(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = mocker.Mock(spec=vim.ClusterComputeResource)
        self.test_esxi.Destroy_Task = mocker.Mock(return_value=MockVsphereTask())
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)
        module_args = dict(
            datacenter='foo',
            cluster='foo',
            esxi_host_name=self.test_esxi.name,
            state='absent',
        )

        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.test_esxi.Destroy_Task.assert_called_once_with()
        self.test_esxi.parent.Destroy_Task.assert_not_called()

    def test_check_mode(self, mocker):
        self.__prepare(mocker)

        self.test_esxi.parent = self.mock_folder
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=self.test_esxi)

        # move
        module_args = dict(
            cluster='foo',
            datacenter='foo',
            esxi_host_name=self.test_esxi.name,
            esxi_username="foo",
            esxi_password="foo",
            _ansible_check_mode=True,
        )
        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.mock_cluster.MoveHostInto_Task.assert_not_called()

        # remove
        module_args = dict(
            datacenter='foo',
            folder="foo/vm/bar",
            esxi_host_name=self.test_esxi.name,
            state='absent',
            _ansible_check_mode=True,
        )
        result = run_module(module_entry=module_main, module_args=module_args)
        assert result["changed"] is True
        self.mock_folder.Destroy_Task.assert_not_called()

    def test_folder_paths_are_absolute_true(self, mocker):
        self.__prepare(mocker)
        get_folder_mock = mocker.patch.object(VmwareHost, 'get_folder_by_absolute_path', return_value=self.mock_folder)
        self.test_esxi.parent = self.mock_folder
        self.mock_folder.AddStandaloneHost.return_value = MockVsphereTask()
        self.mock_folder.AddStandaloneHost.return_value.info.result = self.test_esxi
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=None)

        module_args = dict(
            datacenter='datacenter',
            folder="/other/dc/folder/datacenter/host/my",
            esxi_host_name="esxi-host",
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo",
            folder_paths_are_absolute=True,
        )

        run_module(module_entry=module_main, module_args=module_args)
        get_folder_mock.assert_called_with(folder_path="/other/dc/folder/datacenter/host/my", fail_on_missing=True)

    def test_folder_paths_are_absolute_false(self, mocker):
        self.__prepare(mocker)
        get_folder_mock = mocker.patch.object(VmwareHost, 'get_folder_by_absolute_path', return_value=self.mock_folder)
        self.mock_folder.AddStandaloneHost.return_value = MockVsphereTask()
        self.mock_folder.AddStandaloneHost.return_value.info.result = self.test_esxi
        mocker.patch.object(VmwareHost, 'get_esxi_host_by_name_or_moid', return_value=None)

        module_args = dict(
            datacenter='datacenter',
            folder="my/relative/path",
            esxi_host_name="esxi-host",
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo",
            folder_paths_are_absolute=False,
        )

        run_module(module_entry=module_main, module_args=module_args)
        get_folder_mock.assert_called_with(folder_path="datacenter/host/my/relative/path", fail_on_missing=True)

        get_folder_mock.reset_mock()
        module_args = dict(
            datacenter='datacenter',
            folder="my/relative/path",
            esxi_host_name="esxi-host",
            ssl_thumbprint='fdsfadf',
            esxi_username="foo",
            esxi_password="foo",
        )

        run_module(module_entry=module_main, module_args=module_args)
        get_folder_mock.assert_called_with(folder_path="datacenter/host/my/relative/path", fail_on_missing=True)
