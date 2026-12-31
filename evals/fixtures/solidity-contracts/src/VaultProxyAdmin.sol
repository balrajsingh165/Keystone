// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.28;

/// @title VaultProxyAdmin
/// @notice Old helper the pilot used to run maintenance code against vault storage.
contract VaultProxyAdmin {
    /// @notice Runs `data` from `target` in this contract's context.
    function run(address target, bytes calldata data) external returns (bytes memory) {
        (bool ok, bytes memory result) = target.delegatecall(data);
        require(ok, "failed");
        return result;
    }
}
